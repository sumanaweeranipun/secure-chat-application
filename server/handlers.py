# server/handlers.py
import sqlite3

from data.repo import UserRepo, MessageRepo
from security.security import Security

class Handlers:
    def __init__(self, db_path):
        # Initialize Database Modules
        self.users = UserRepo(db_path)
        self.msgs  = MessageRepo(db_path)
        self.sec   = Security()

    def handle_auth(self, pkt, client):
        """Extracts credentials from the packet and passes them to the database. Also return the acknowledgment packet"""
        username = pkt.get("username", "")
        password = pkt.get("password", "")
        ok = self.users.verify_login(username, password, self.sec)
        
        if ok:
            return {"type": "ack", "ok": True}
        else:
            return {"type": "ack", "ok": False, "msg": "Invalid credentials"}

    def handle_auth_reuse(self, pkt, client):
        """Called when chat_ui.py reconnects with an existing session (no password needed).
        Just acknowledges — server_main already registered the socket in _online."""
        return {"type": "ack", "ok": True}

    def handle_register(self, pkt, client):
        username = pkt.get("username", "").strip()
        password = pkt.get("password", "")

        if len(username) < 3:
            return {"type": "ack", "ok": False, "msg": "Username must be at least 3 characters"}
        if len(password) < 4:
            return {"type": "ack", "ok": False, "msg": "Password must be at least 4 characters"}

        try:
            self.users.create_user(username, self.sec.hash_password(password))
            return {"type": "ack", "ok": True, "msg": "Account created"}
        except sqlite3.IntegrityError:
            return {"type": "ack", "ok": False, "msg": "Username already exists"}
        except Exception as e:
            print(f"Registration error: {e}")
            return {"type": "ack", "ok": False, "msg": "Registration failed"}

    def handle_msg(self, pkt, client):
        """Extracts the message details and passes them to the DB for storage. Returns an acknowledgment so the server knows it can broadcast."""
        sender = pkt.get("from")
        to = pkt.get("to")
        body = pkt.get("body", "")

        try:
            self.msgs.save(sender=sender, to=to, body=body)
            return {"type": "ack", "ok": True}
        except Exception as e:
            print(f"Database save error: {e}")
            return {"type": "ack", "ok": False, "msg": "Failed to save message"}

    def handle_history(self, pkt, client):
        """Fetches the conversation history between two users and returns it
        in the format chat_ui.py expects:
            {"type": "history", "other": <username>, "messages": [...]}
        Each message: {"from": str, "to": str, "body": str, "time": str}
        """
        me    = pkt.get("me", "")
        other = pkt.get("other", "")

        try:
            raw = self.msgs.get_conversation(me, other)
            # Normalise whatever the repo returns into the expected shape.
            # Supports both dict rows and sqlite3.Row / namedtuple objects.
            messages = []
            for row in raw:
                if isinstance(row, dict):
                    messages.append({
                        "from": row.get("sender") or row.get("from", ""),
                        "to":   row.get("to", ""),
                        "body": row.get("body", ""),
                        "time": row.get("time") or row.get("timestamp", ""),
                    })
                else:
                    # sqlite3.Row or similar — access by index/attr
                    messages.append({
                        "from": getattr(row, "sender", None) or getattr(row, "from_user", str(row[0])),
                        "to":   getattr(row, "to",     str(row[1])),
                        "body": getattr(row, "body",   str(row[2])),
                        "time": getattr(row, "time",   "") or getattr(row, "timestamp", ""),
                    })
            return {"type": "history", "other": other, "messages": messages}
        except Exception as e:
            print(f"History fetch error: {e}")
            return {"type": "history", "other": other, "messages": []}
