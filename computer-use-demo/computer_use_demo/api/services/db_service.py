from ..business_logic.db import db
class DBService:
    def __init__(self):
        self.db = db #import singleton
    
    def create_session(self, session_id: str):
        self.db.create_session(session_id)
        
    def get_session(self, session_id: str):
        return self.db.get_session(session_id)
    
    def add_message(self, session_id: str, role: str, content: str):
        self.db.add_message(session_id, role, content)
        
    def get_history(self, session_id: str):
        return self.db.get_history(session_id)
    
    def list_sessions(self):
        return self.db.list_sessions()
    
db_service = DBService()