# common/active_users.py
import threading
import time

USERS = {}
ONLINE_USERS = set()

def register_user(username, password):
    if username in USERS:
        return False
    USERS[username] = password
    return True

def login_user(username, password):
    if USERS.get(username) == password:
        ONLINE_USERS.add(username)
        return True
    return False

def logout_user(username):
    ONLINE_USERS.discard(username)

def get_online_users():
    return list(ONLINE_USERS)

def simulate_activity():
    demo_users = ["Alice", "Bob", "Charlie", "Emma"]
    for u in demo_users:
        USERS.setdefault(u, "123")

    def worker():
        while True:
            for u in demo_users:
                ONLINE_USERS.add(u)
                time.sleep(3)
                ONLINE_USERS.discard(u)
                time.sleep(2)

    threading.Thread(target=worker, daemon=True).start()

