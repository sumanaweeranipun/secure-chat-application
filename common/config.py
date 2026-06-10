# common/config.py
from pathlib import Path
import sys

SERVER_HOST = "10.107.78.52"
SERVER_PORT = 6000

if getattr(sys, "frozen", False):
    PROJECT_ROOT = Path(sys.executable).resolve().parent
else:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = str(PROJECT_ROOT / "data" / "chat.db")

TLS_ENABLED = True
TLS_CERT_FILE = str(PROJECT_ROOT / "security" / "certs" / "server.crt")
TLS_KEY_FILE = str(PROJECT_ROOT / "security" / "certs" / "server.key")
