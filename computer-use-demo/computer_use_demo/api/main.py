import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware  
from pydantic import BaseModel
from typing import Optional
from .agent_executor import run_computer_agent

# Importujemy nasze moduły
from .manager import manager
from .db import db

app = FastAPI(title="Computer Use Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Pozwala na dostęp z każdego miejsca (w tym file://)
    allow_credentials=True,
    allow_methods=["*"],  # Pozwala na POST, GET, OPTIONS itd.
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

# --- ENDPOINT STARTOWY (To naprawi 404 na "GET /") ---
@app.get("/")
async def root():
    return {"status": "running", "message": "Computer Use API is ready"}

@app.post("/sessions")
async def create_session():
    """Tworzy nową sesję i zwraca ID"""
    session_id = manager.create_new_session()
    return {"session_id": session_id, "status": "created"}

@app.get("/sessions/{session_id}")
async def get_session_info(session_id: str):
    """Pobiera status i historię sesji"""
    session = db.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    history = db.get_history(session_id)
    return {"session": session, "history": history}

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """Kanał komunikacji w czasie rzeczywistym"""
    # Sprawdź czy sesja istnieje
    if not db.get_session(session_id):
        await websocket.close(code=4000)
        return

    await manager.connect(websocket, session_id)
    try:
        while True:
            # Odbieramy wiadomości od klienta (np. polecenia tekstowe)
            data = await websocket.receive_text()
            # dodajemy do db 
            db.add_message(session_id, "user", data)
            # uruchamiamy agenta w tle dzieki asyncio.create_task zamiast background tasks bo to ws
            asyncio.create_task(run_computer_agent(session_id, data))
    except WebSocketDisconnect:
        manager.disconnect(session_id)

    
@app.post("/sessions/{session_id}/messages")
async def send_message(session_id: str, request: ChatRequest, background_tasks: BackgroundTasks):
    if not db.get_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Zapisujemy wiadomość użytkownika natychmiast
    db.add_message(session_id, "user", request.message)
    
    # Uruchamiamy agenta w tle (Concurrent Session Support!)
    background_tasks.add_task(run_computer_agent, session_id, request.message)
    
    return {"status": "agent_started"}