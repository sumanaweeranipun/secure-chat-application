# server/server_main.py
import socket, json, threading, ssl
from pathlib import Path
from server.protocol import is_valid_packet, create_packet
from server.handlers import Handlers
from common.config import SERVER_HOST, SERVER_PORT, DB_PATH, TLS_ENABLED, TLS_CERT_FILE, TLS_KEY_FILE

class ChatServer:
    def __init__(self):
        self.h = Handlers(DB_PATH)
        # Dictionary mapping client sockets to their usernames
        self.clients = {}
        # Thread lock to prevent race conditions during joins/leaves
        self.clients_lock = threading.Lock()

    def start(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Allow immediate reuse of the port if the server is restarted quickly
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((SERVER_HOST, SERVER_PORT))
        s.listen(20)
        tls_context = self._create_tls_context() if TLS_ENABLED else None
        mode = "TLS" if TLS_ENABLED else "plain TCP"
        print(f"Server listening on {SERVER_HOST}:{SERVER_PORT} ({mode})")
        
        while True:
            raw_client, addr = s.accept()
            try:
                c = tls_context.wrap_socket(raw_client, server_side=True) if tls_context else raw_client
            except ssl.SSLError as e:
                print(f"[!] TLS handshake failed from {addr}: {e}")
                raw_client.close()
                continue

            with self.clients_lock:
                self.clients[c] = None  # Start as unauthenticated
            print(f"[+] New connection from {addr}")
            threading.Thread(target=self._client_loop, args=(c, addr), daemon=True).start()

    def _create_tls_context(self):
        cert_path = Path(TLS_CERT_FILE)
        key_path = Path(TLS_KEY_FILE)
        if not cert_path.exists() or not key_path.exists():
            raise FileNotFoundError(
                "TLS is enabled, but certificate files were not found. "
                f"Expected certificate at {cert_path} and key at {key_path}. "
                "Run security/generate_dev_cert.py or set TLS_ENABLED = False in common/config.py."
            )

        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.load_cert_chain(certfile=str(cert_path), keyfile=str(key_path))
        return context

    def broadcast(self, pkt):
        """Sends a JSON packet to all authenticated clients."""
        data = (json.dumps(pkt) + "\n").encode()
        with self.clients_lock:
            for c, username in self.clients.items():
                if username is not None:  # Only send to logged-in users
                    try:
                        c.sendall(data)
                    except Exception:
                        pass # Ignore broken pipes

    def _broadcast_active_users(self):
        """Generates a list of currently logged-in users and sends it to all clients."""
        active_users = []
        with self.clients_lock:
            for username in self.clients.values():
                if username is not None:
                    active_users.append(username)
        
        # Create a specific packet for the GUI to interpret
        user_list_pkt = create_packet("active_users", {"users": active_users})
        self.broadcast(user_list_pkt)

    def _client_loop(self, c, addr):
        """Constantly listens for incoming packets from a specific client."""
        buf = b""
        try:
            while True:
                chunk = c.recv(4096)
                if not chunk: 
                    break # Client gracefully closed connection
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    try:
                        pkt = json.loads(line.decode())
                    except json.JSONDecodeError:
                        continue # Ignore malformed JSON

                    if not is_valid_packet(pkt):
                        c.sendall(b'{"type":"error","msg":"invalid protocol"}\n')
                        continue

                    self._dispatch(pkt, c)
        except (ConnectionResetError, socket.error):
            # Catch forceful disconnects (e.g., someone closing their laptop on the LAN)
            pass
        finally:
            self._handle_disconnect(c, addr)

    def _handle_disconnect(self, c, addr):
        """Cleans up when a client disconnects and notifies others."""
        print(f"[-] Connection closed from {addr}")
        username = None
        with self.clients_lock:
            if c in self.clients:
                username = self.clients[c]
                del self.clients[c]
        c.close()

        # If they were logged in, notify everyone else
        if username:
            leave_pkt = create_packet("broadcast", {"sender": "Server", "body": f"{username} has left the chat."})
            self.broadcast(leave_pkt)
            # Update everyone's online user list
            self._broadcast_active_users()

    def _dispatch(self, pkt, client):
        """Routes packets to the appropriate handler based on their type."""
        t = pkt["type"]
        
        if t == "auth":
            resp = self.h.handle_auth(pkt, client)
            if resp.get("ok"):
                username = pkt.get("username")
                with self.clients_lock:
                    self.clients[client] = username
                
                # Acknowledge login to the specific client
                client.sendall((json.dumps(resp)+"\n").encode())
                
                # Broadcast to the room that a new user joined
                join_pkt = create_packet("broadcast", {"sender": "Server", "body": f"{username} has joined the chat."})
                self.broadcast(join_pkt)
                self._broadcast_active_users()
            else:
                client.sendall((json.dumps(resp)+"\n").encode())

        elif t == "register":
            resp = self.h.handle_register(pkt, client)
            client.sendall((json.dumps(resp)+"\n").encode())

        elif t == "auth_reuse":
            # Handle the GUI's quick reconnect feature
            resp = self.h.handle_auth_reuse(pkt, client)
            username = pkt.get("username")
            if username:
                with self.clients_lock:
                    self.clients[client] = username
                self._broadcast_active_users()
            client.sendall((json.dumps(resp)+"\n").encode())

        elif t == "msg":
            resp = self.h.handle_msg(pkt, client)
            if resp.get("ok"):
                username = self.clients.get(client, "Unknown")
                brd_pkt = create_packet("broadcast", {"sender": username, "body": pkt.get("body")})
                self.broadcast(brd_pkt)
            else:
                client.sendall((json.dumps(resp)+"\n").encode())
                
        elif t == "history":
            # Route the history request to your newly added handler
            resp = self.h.handle_history(pkt, client)
            client.sendall((json.dumps(resp)+"\n").encode())
            
        elif t == "active_users":
            active_users = []
            
            with self.clients_lock:
                for username in self.clients.values():
                    if username is not None:
                        active_users.append(username)
             
            pkt = create_packet("active_users", {"users": active_users})
            client.sendall((json.dumps(pkt) + "\n").encode())
           
        else:
            client.sendall(b'{"type":"error","msg":"unknown command"}\n')

if __name__ == "__main__":
    ChatServer().start()
