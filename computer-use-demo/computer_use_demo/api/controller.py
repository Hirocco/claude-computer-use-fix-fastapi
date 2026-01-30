from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware  
from pydantic import BaseModel

from .business_logic.manager import manager # connect/disconnect
from .services.session_service import session_service # connection to business logic besides connections

app = FastAPI(title="Computer Use Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

@app.get("/")
async def root():
    return {"status": "running", "message": "Computer Use API is ready"}

@app.post("/sessions")
async def create_session():
    """Deleguje logikę tworzenia sesji do serwisu"""
    session_id = session_service.create_new_session()
    return {"session_id": session_id, "status": "created"}

@app.get("/sessions/{session_id}")
async def get_session_info(session_id: str):
    """Pobiera dane sesji przez serwis"""
    data = session_service.get_session_details(session_id)
    if not data:
        raise HTTPException(status_code=404, detail="Session not found")
    return data

@app.get("/sessions")
async def list_sessions():
    return session_service.list_all_sessions()

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """
    Endpoint WebSocket jest teraz tylko 'bramką'.
    """
    # Sprawdzenie istnienia sesji (korzystamy z serwisu, by nie importować db bezpośrednio)
    if not session_service.get_session_details(session_id):
        await websocket.close(code=4000)
        return

    # Manager obsługuje techniczne połączenie (accept, active_connections)
    await manager.connect(websocket, session_id)
    
    try:
        while True:
            # 1. Odbiór danych (IO)
            data = await websocket.receive_text()
            
            # 2. Delegacja logiki biznesowej do serwisu
            # Kontroler nie musi wiedzieć, że tam jest AgentExecutor czy asyncio
            await session_service.handle_websocket_message(session_id, data)
            
    except WebSocketDisconnect:
        manager.disconnect(session_id)

@app.post("/sessions/{session_id}/messages")
async def send_message(session_id: str, request: ChatRequest):
    """Endpoint HTTP do wysyłania wiadomości (np. dla testów bez WS)"""
    if not session_service.get_session_details(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Używamy tej samej metody co w WebSocket - DRY (Don't Repeat Yourself)
    await session_service.handle_websocket_message(session_id, request.message)
    
    return {"status": "agent_started"}