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
    api_key = "urapikey"
    if not api_key:
        print("[CRITICAL] key not found")
        await manager.send_update(session_id, "error", "Brak klucza API - sprawdź .env")
        return
    
    
    # get history from DB (protects chat history when refreshing)
    try:
        history = db.get_history(session_id)
        # sqldb format - Anthropic format
        messages = []
        for m in history:
            role = m["role"]
            if role =="tool":
                continue
            messages.append({"role": m["role"], "content": m["content"]})
    except Exception as e:
        print(f"Issue with restoring session {session_id}: {e}")
        messages = []
    # add users message 
    messages.append({"role": "user", "content": user_input})
    
    print(f"Messages to deliver: {len(messages)}")

    # get output callbacks what this żanklod thinks 
    def output_callback(content_block):
        print(f"[AI] {str(content_block)[:50]}...")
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

    # Sends raw data to console
    def api_callback(request, response, error):
        from typing import Any
        if error:
            print(f"[DEBUG] API Error: {error}")
        schedule_callback(manager.send_update(session_id, "raw", "API exchange completed"))   
    # here is where magic happens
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
        print(f"[CRITICAL] sampling loop failed we are doomed: {e}")
        traceback.print_exc() # show me whats wrong
        await manager.send_update(session_id, "error", str(e))
