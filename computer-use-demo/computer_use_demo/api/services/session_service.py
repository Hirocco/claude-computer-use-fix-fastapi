import asyncio
from ..business_logic.manager import manager
from ..services.db_service import db_service
from ..business_logic.agent_executor import AgentExecutor

class SessionService:
    def create_new_session(self) -> str:
        """Deleguje tworzenie sesji do managera (który zapisuje w DB)"""
        return manager.create_new_session()

    def get_session_details(self, session_id: str):
        """Pobiera informacje o sesji i historię"""
        session = db_service.get_session(session_id)
        if not session:
            return None
        history = db_service.get_history(session_id)
        return {"session": session, "history": history}

    def list_all_sessions(self):
        return db_service.list_sessions()

    async def handle_websocket_message(self, session_id: str, message: str):
        """
        Główna logika orkiestracji:
        1. Zapis wiadomości usera
        2. Dynamiczne uruchomienie agenta w tle (Non-blocking)
        """
        # 1. Zapisz wiadomość użytkownika
        db_service.add_message(session_id, "user", message)

        # 2. Zainicjalizuj agenta dla tego konkretnego zapytania
        # Tworzymy nową instancję, bo AgentExecutor w __init__ przyjmuje user_input
        agent = AgentExecutor(session_id, message)

        # 3. Uruchom w tle (Fire and Forget) - kluczowe dla "no queuing"
        asyncio.create_task(agent.run_computer_agent())

# Singleton
session_service = SessionService()