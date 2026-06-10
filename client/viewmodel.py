from client.client_network import ClientNetwork

class ViewModel:
    def __init__(self):
        self.net = ClientNetwork(on_message=self.on_message)

        # ✅ state for UI
        self.username = ""
        self.auth_response = None
        self.messages = []
        self.online_users = set()

    def login(self, username, password):
        self.username = username
        self.auth_response = None
        self.net.connect()
        self.net.send({
            "type": "auth",
            "username": username,
            "password": password
        })

    def send_message(self, body, to=None):
        if not body:
            return

        self.net.send({
            "type": "msg",
            "from": self.username,
            "to": to,
            "body": body
        })

    def on_message(self, packet):
        print( packet)
        if packet.get("type") == "ack":
            if self.auth_response is None:
                self.auth_response = packet
            return
#change handler (typs >nipun)
        if packet.get("type") in ("msg","broadcast"):
            self.messages.append(packet)
#user type updated(05/21/2026>Nipun)
        elif packet.get("type") == "active_users":
            self.online_users = set(packet.get("users",[]))

        elif packet.get("type") == "history":
            self.messages.extend(packet.get("messages", []))

        elif packet.get("type") == "error":
            print("Error:", packet)
