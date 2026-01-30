import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel

# --- MODELE DANYCH (Pydantic) ---
class Message(BaseModel):
    role: str
    content: str  
    timestamp: str

class Session(BaseModel):
    session_id: str
    status: str
    created_at: str
    last_active: str

# --- sqlite wrapper  ---
class Database:
    def __init__(self, db_path="sessions.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    status TEXT,
                    created_at TEXT,
                    last_active TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    role TEXT,
                    content TEXT,
                    timestamp TEXT,
                    FOREIGN KEY(session_id) REFERENCES sessions(session_id)
                )
            """)

    def create_session(self, session_id: str):
        now = datetime.now().isoformat()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO sessions (session_id, status, created_at, last_active) VALUES (?, ?, ?, ?)",
                [session_id, "active", now, now]
            )

    def get_session(self, session_id: str) -> Optional[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM sessions WHERE session_id = ?", [session_id])
            row = cursor.fetchone()
            # zip for proper dict conversion
            return dict(zip(row.keys(), row)) if row else None

    def add_message(self, session_id: str, role: str, content: str):
        now = datetime.now().isoformat()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
                [session_id, role, content, now]
            )
            # update ts
            conn.execute("UPDATE sessions SET last_active = ? WHERE session_id = ?", [now, session_id])

    def get_history(self, session_id: str) -> List[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT role, content, timestamp FROM messages WHERE session_id = ? ORDER BY id ASC", [session_id])
            return [dict(zip(row.keys(), row)) for row in cursor.fetchall()]

    def list_sessions(self) -> List[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM sessions ORDER BY last_active ASC")
            return [dict(zip(row.keys(), row)) for row in cursor.fetchall()]
db = Database()