import asyncio
import os
from .manager import manager
from .db import db
# Importujemy dokładnie to, co jest w Twoim loop.py
from computer_use_demo.loop import sampling_loop, APIProvider
import traceback

def schedule_callback(coro):
    asyncio.create_task(coro)

async def run_computer_agent(session_id: str, user_input: str):
    """
    Uruchamia pętlę agenta dla konkretnej sesji.
    """
    print(f"\n--- [DEBUG] Uruchamianie agenta dla sesji: {session_id} ---")
    
    # 1. SPRAWDZENIE KLUCZA API
    api_key = "here-is-your-api-key"
    if not api_key:
        print("❌ [CRITICAL] Brak zmiennej ANTHROPIC_API_KEY w kontenerze!")
        await manager.send_update(session_id, "error", "Brak klucza API - sprawdź .env")
        return
    else:
        print(f"✅ [DEBUG] API Key wykryty: {api_key}")
    
    # Pobierz historię z bazy
    try:
        history = db.get_history(session_id)
        # Konwertujemy format DB na format API Anthropic (BetaMessageParam)
        messages = []
        for m in history:
            role = m["role"]
            if role =="tool":
                continue
            messages.append({"role": m["role"], "content": m["content"]})
    except Exception as e:
        print(f"Błąd podczas pobierania historii dla sesji {session_id}: {e}")
        messages = []
    # Dodaj nową wiadomość użytkownika
    messages.append({"role": "user", "content": user_input})
    
    print(f"📦 [DEBUG] Liczba wiadomości do wysłania: {len(messages)}")

    # Przesyła tekst/myśli agenta
    def output_callback(content_block):
        print(f"[THOUGHT] {str(content_block)[:50]}...")
        if isinstance(content_block, dict) and content_block.get("type") == "text":
            content = content_block.get("text", "")
        else:
            content = str(content_block)
        schedule_callback(manager.send_update(session_id, "assistant", str(content)))

    def tool_output_callback(result, tool_use_id):
        print(f"[TOOL] ID: {tool_use_id}")
        status = "Success" if not result.error else f"Error: {result.error}"
        content = f"Action {tool_use_id}: {status}"
        schedule_callback(manager.send_update(session_id, "tool", content))

    # Przesyła surowe dane z API do debugowania
    def api_callback(request, response, error):
        from typing import Any
        if error:
            print(f"[DEBUG] API Error: {error}")
        schedule_callback(manager.send_update(session_id, "raw", "API exchange completed"))   
    # Uruchamiamy pętlę
    print("[DEBUG] sampling_loop start")
    try:
        await sampling_loop(
            model="claude-sonnet-4-5-20250929",
            provider=APIProvider.ANTHROPIC,
            system_prompt_suffix="",
            messages=messages,
            output_callback=output_callback,
            tool_output_callback=tool_output_callback,
            api_response_callback=api_callback,
            api_key=api_key,
            tool_version="computer_use_20250124", 
        )
    except Exception as e:
        print(f"[CRITICAL] Błąd w sampling_loop: {e}")
        traceback.print_exc() # drzewo wywolan bledow 
        await manager.send_update(session_id, "error", str(e))
