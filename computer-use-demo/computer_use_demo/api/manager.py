import asyncio
import uuid
import json
from typing import Dict
from fastapi import WebSocket
from .db import db

class SessionManager:
    def __init__(self):
        # Przechowujemy aktywne połączenia WebSocket w pamięci
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        self.active_connections[session_id] = websocket
        
        # Przy połączeniu wyślij historię z bazy
        try:
            history = db.get_history(session_id)
            await websocket.send_json({"type": "history", "data": history})
        except Exception as e:
            print(f"Błąd podczas wysyłania historii do sesji {session_id}: {e}")

    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]

    async def send_update(self, session_id: str, message_type: str, content: str):
        """Wysyła wiadomość do klienta przez WebSocket i zapisuje w bazie"""
        
        # 1. Wyślij przez WebSocket (jeśli klient jest podłączony)
        if session_id in self.active_connections:
            websocket = self.active_connections[session_id]
            try:
                await websocket.send_json({
                    "type": message_type,
                    "content": content
                })
            except Exception:
                print(f"Błąd wysyłania do sesji {session_id}")
                self.disconnect(session_id)
        # 2. Zapisz w bazie (jeśli to wiadomość czatu)
        if message_type in ["user", "assistant", "tool"]:
            try:
                db.add_message(session_id, message_type, content)
            except Exception as e:
                print(f"Błąd podczas zapisywania wiadomości do sesji {session_id}: {e}")

    def create_new_session(self) -> str:
        session_id = str(uuid.uuid4())
        try:
            db.create_session(session_id)
        except Exception as e:
            print(f"Błąd podczas tworzenia nowej sesji {session_id}: {e}")
        return session_id

manager = SessionManager()