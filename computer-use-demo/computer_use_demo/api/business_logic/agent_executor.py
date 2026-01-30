from .manager import manager
from ..services.db_service import db_service # Importujemy dokładnie to, co jest w Twoim loop.py
from computer_use_demo.loop import sampling_loop, APIProvider
import traceback

class AgentExecutor:
    def __init__(self, session_id: str, user_input: str):
        self.model = "claude-sonnet-4-5-20250929"
        self.api_provider = APIProvider.ANTHROPIC
        self.api_key = ""
        self.suffix = ""
        self.session_id = session_id
        self.user_input = user_input
        
    def output_callback(self,content_block):
        print(f"[AI] {str(content_block)[:50]}...")
        if isinstance(content_block, dict) and content_block.get("type") == "text":
            content = content_block.get("text", "")
        else:
            content = str(content_block)
        db_service.add_message(self.session_id, "assistant", str(content))
        manager.schedule_callback(manager.send_update(self.session_id, "assistant", str(content)))
    
    def tool_output_callback(self, result, tool_use_id):
        print(f"[TOOL] ID: {tool_use_id}")
        status = "Success" if not result.error else f"Error: {result.error}"
        content = f"Action {tool_use_id}: {status}"
        db_service.add_message(self.session_id, "tool", str(content))
        manager.schedule_callback(manager.send_update(self.session_id, "tool", content))
    
    def api_callback(self, request, response, error):
        if error:
            print(f"[DEBUG] API Error: {error}")
        manager.schedule_callback(manager.send_update(self.session_id, "raw", "API exchange completed"))   
        
    async def get_chat_history(self):
        try: 
            history = db_service.get_history(self.session_id)
            messages = []
            for m in history:
                role = m["role"]
                # since there is no tool role in antrhopic but we use it for clarification
                if role =="tool":
                    continue
                messages.append({"role": m["role"], "content": m["content"]})
        except Exception as e:
            print(f"Couldn't retrive session - {self.session_id}: {e}")
            messages = []
            
        print(f"Messages to deliver: {len(messages)}")
        return messages
    
    async def run_computer_agent(self):
        if not self.api_key:
            await manager.send_update(self.session_id, "error", "API key is required to run the agent.")
            raise ValueError("API key is required to run the agent.")
        try:
            messages = await self.get_chat_history()
            await sampling_loop(
                model=self.model,
                provider=self.api_provider,
                system_prompt_suffix=self.suffix,
                messages=messages,
                output_callback=self.output_callback,
                tool_output_callback=self.tool_output_callback,
                api_response_callback=self.api_callback,
                api_key=self.api_key,
                tool_version="computer_use_20250124", 
            )
        except Exception as e:
            print(f"[CRITICAL] sampling loop failed we are doomed: {e}")
            traceback.print_exc() # show me whats wrong
            await manager.send_update(self.session_id, "error", str(e))     
        
        