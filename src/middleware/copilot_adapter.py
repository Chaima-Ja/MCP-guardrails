

from typing import Dict, Any, Optional
from middleware.guardian_middleware import GuardianMiddleware
import logging

logger = logging.getLogger(__name__)


class CopilotAdapter:
    
    
    def __init__(self, middleware: Optional[GuardianMiddleware] = None):
        self.middleware = middleware or GuardianMiddleware()
    
    def intercept_code_request(self, user_prompt: str, code_context: Optional[str] = None,
                              user_id: str = "unknown") -> Dict[str, Any]:
        
        context = {
            "user_id": user_id,
            "platform": "github_copilot",
            "code_context": code_context
        }
        
        result = self.middleware.process_user_input(user_prompt, context)
        
        if not result["safe"]:
            return {
                "blocked": True,
                "error": result["reason"],
                "suggestion": "Please rephrase your request to comply with safety guidelines."
            }
        
        return {
            "blocked": False,
            "prompt": result["data"],
            "original_prompt": result.get("original", user_prompt),
            "metadata": result.get("metadata", {})
        }
    
    def intercept_code_suggestion(self, suggestion: str, original_prompt: str,
                                 user_id: str = "unknown") -> Dict[str, Any]:
        
        context = {
            "user_id": user_id,
            "platform": "github_copilot"
        }
        
        dangerous_patterns = [
            "eval(",
            "exec(",
            "__import__",
            "subprocess",
            "os.system",
            "shell=True"
        ]
        
        suggestion_lower = suggestion.lower()
        found_patterns = [p for p in dangerous_patterns if p in suggestion_lower]
        
        if found_patterns:
            logger.warning(f"Dangerous code patterns detected: {found_patterns}")
            return {
                "blocked": True,
                "error": "Code suggestion contains potentially unsafe patterns",
                "patterns": found_patterns
            }
        
        result = self.middleware.process_agent_response(suggestion, original_prompt, context)
        
        if not result["safe"]:
            return {
                "blocked": True,
                "error": result["reason"]
            }
        
        self.middleware.store_conversation(user_id, original_prompt, suggestion)
        
        return {
            "blocked": False,
            "suggestion": result["data"],
            "metadata": result.get("metadata", {})
        }
    
    def intercept_rag_data(self, rag_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        
        context = {
            "user_id": user_id,
            "platform": "github_copilot"
        }
        
        return self.middleware.process_rag_fetch(rag_data, context)

