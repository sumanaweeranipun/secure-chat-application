# data/repo.py
import sqlite3
from typing import Optional


class BaseRepo:
    def __init__(self, db_path):
        self.db_path = db_path

    def _conn(self):
        return sqlite3.connect(self.db_path)


class UserRepo(BaseRepo):
    def create_user(self, username, password_hash):
        with self._conn() as c:
            c.execute(
                "INSERT INTO users(username, password_hash) VALUES (?, ?)",
                (username, password_hash),
            )

    def find_by_username(self, username) -> Optional[tuple]:
        with self._conn() as c:
            cur = c.execute(
                "SELECT user_id, username, password_hash FROM users WHERE username = ?",
                (username,),
            )
            return cur.fetchone()

    def verify_login(self, username, password_plain, security) -> bool:
        row = self.find_by_username(username)
        if not row:
            return False
        return security.verify_password(password_plain, row[2])


class MessageRepo(BaseRepo):
    # ── Internal helper ───────────────────────────────────────────────────────
    def _get_user_id(self, conn, username) -> Optional[int]:
        """Resolve a username string to its integer user_id."""
        cur = conn.execute(
            "SELECT user_id FROM users WHERE username = ?", (username,)
        )
        row = cur.fetchone()
        return row[0] if row else None

    # ── Save ──────────────────────────────────────────────────────────────────
    def save(self, sender: str, to: str, body: str):
        """Store a message.
        FIX: original code passed raw username strings into sender_id/receiver_id
        (integer FK columns). Now resolves usernames to user_ids first.
        """
        with self._conn() as c:
            sender_id   = self._get_user_id(c, sender)
            receiver_id = self._get_user_id(c, to)
            if sender_id is None or receiver_id is None:
                raise ValueError(
                    f"Unknown user — sender={sender!r}, to={to!r}"
                )
            c.execute(
                """
                INSERT INTO messages(sender_id, receiver_id, room, body)
                VALUES (?, ?, NULL, ?)
                """,
                (sender_id, receiver_id, body),
            )

    # ── History ───────────────────────────────────────────────────────────────
    def get_conversation(self, me: str, other: str) -> list:
        """Return all messages between two users, oldest first.
        Each item is a dict: {from, to, body, time}
        Used by handlers.handle_history() which feeds chat_ui._load_history().
        """
        with self._conn() as c:
            me_id    = self._get_user_id(c, me)
            other_id = self._get_user_id(c, other)
            if me_id is None or other_id is None:
                return []

            cur = c.execute(
                """
                SELECT
                    u_from.username  AS from_user,
                    u_to.username    AS to_user,
                    m.body,
                    m.ts
                FROM messages m
                JOIN users u_from ON u_from.user_id = m.sender_id
                JOIN users u_to   ON u_to.user_id   = m.receiver_id
                WHERE
                    (m.sender_id = ? AND m.receiver_id = ?)
                 OR (m.sender_id = ? AND m.receiver_id = ?)
                ORDER BY m.ts ASC
                """,
                (me_id, other_id, other_id, me_id),
            )
            return [
                {
                    "from": row[0],
                    "to":   row[1],
                    "body": row[2],
                    "time": row[3] or "",
                }
                for row in cur.fetchall()
            ]
