

from typing import Dict, Any, Optional
from middleware.guardian_middleware import GuardianMiddleware
import logging

logger = logging.getLogger(__name__)


class ClaudeDesktopAdapter:
    
    
    def __init__(self, middleware: Optional[GuardianMiddleware] = None):
        self.middleware = middleware or GuardianMiddleware()
    
    def intercept_user_message(self, message: str, user_id: str, 
                              session_id: Optional[str] = None) -> Dict[str, Any]:
        
        context = {
            "user_id": user_id,
            "session_id": session_id,
            "platform": "claude_desktop"
        }
        
        result = self.middleware.process_user_input(message, context)
        
        if not result["safe"]:
            return {
                "blocked": True,
                "error": result["reason"],
                "original_message": message
            }
        
        return {
            "blocked": False,
            "message": result["data"],
            "original_message": result.get("original", message),
            "similar_prompts": result.get("similar_prompts", []),
            "metadata": result.get("metadata", {})
        }
    
    def intercept_claude_response(self, response: str, original_message: str,
                                 user_id: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        
        context = {
            "user_id": user_id,
            "session_id": session_id,
            "platform": "claude_desktop"
        }
        
        result = self.middleware.process_agent_response(response, original_message, context)
        
        if not result["safe"]:
            return {
                "blocked": True,
                "error": result["reason"],
                "fallback_message": "I apologize, but I cannot provide that response due to safety guidelines."
            }
        
        self.middleware.store_conversation(user_id, original_message, response)
        
        return {
            "blocked": False,
            "response": result["data"],
            "metadata": result.get("metadata", {})
        }
    
    def intercept_rag_data(self, rag_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        
        context = {
            "user_id": user_id,
            "platform": "claude_desktop"
        }
        
        return self.middleware.process_rag_fetch(rag_data, context)
    
    def intercept_mcp_data(self, mcp_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        
        context = {
            "user_id": user_id,
            "platform": "claude_desktop"
        }
        
        return self.middleware.process_mcp_data(mcp_data, context)

