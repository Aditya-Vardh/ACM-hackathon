import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
try:
    from backend.config import AI_API_KEY, AI_MODEL
    AI_STATUS = "Configured"
except ImportError:
    AI_STATUS = "Not Configured"

class SwasthyaAI:

    
    def __init__(self):
        self.api_key = AI_API_KEY if AI_STATUS == "Configured" else None
        self.model = AI_MODEL if AI_STATUS == "Configured" else "gpt-4-turbo"
        
    def get_response(self, user_query, context_data=None):
        
        if not self.api_key or self.api_key == "your_ai_api_key_here":
            return (
                "👋 Hello! I'm your SwasthyaGuard AI assistant. "
                "I'm currently in **standby mode** because an API key hasn't been configured yet. "
                "\n\nTo enable my full intelligence, please add your API key in `backend/config.py`. "
                "\n\nOnce configured, I can help you: "
                "\n- Analyze specific hospital risk patterns "
                "\n- Explain complex fraud indicators "
                "\n- Provide audit recommendations "
                "\n- Answer technical questions about the SwasthyaGuard platform."
            )
        
        
        return f"This is a placeholder response for query: '{user_query}'. Please integrate your chosen AI API in `backend/ai_bot.py`."

def get_ai_assistant():
    return SwasthyaAI()
