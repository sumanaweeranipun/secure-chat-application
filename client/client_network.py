import socket
import threading
import json
import ssl
from common.config import SERVER_HOST, SERVER_PORT, TLS_ENABLED, TLS_CERT_FILE

class ClientNetwork:
    def __init__(self, on_message):
        self.sock = None
        self.on_message = on_message

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if TLS_ENABLED:
            context = ssl.create_default_context()
            # TRUST THE SERVER'S SPECIFIC CERTIFICATE (Option 2)
            context.load_verify_locations("security/certs/server.crt")
            # Keep hostname verification ON for security
            self.sock = context.wrap_socket(self.sock, server_hostname=SERVER_HOST)
        self.sock.connect((SERVER_HOST, SERVER_PORT))

        threading.Thread(target=self._listen, daemon=True).start()

    def _listen(self):
        buffer = ""
        while True:
            try:
                data = self.sock.recv(4096).decode()
                if not data:
                    break

                buffer += data

                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    msg = json.loads(line)
                    self.on_message(msg)

            except Exception as e:
                print("Network error:", e)
                break

    def send(self, message):
        print("SENDING:", message)   # VERY IMPORTANT
        try:
            self.sock.sendall((json.dumps(message) + "\n").encode())
        except Exception as e:
            print("Send error:", e)
