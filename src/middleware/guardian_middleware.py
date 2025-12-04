
from typing import Dict, Any, Optional, Callable
from interfaces.plugin_interface import DataSource, ValidationResult
from plugins.guardian_plugin_impl import GuardianPluginImpl
from db.vector_db import add_to_vector_db, search_similar_prompts
from llm.llama_client import query_llama
import logging

logger = logging.getLogger(__name__)


class GuardianMiddleware:
   
    
    def __init__(self, plugin: Optional[GuardianPluginImpl] = None):
        self.plugin = plugin or GuardianPluginImpl()
        self.enable_logging = True
        self.enable_caching = True
        self.enable_vector_search = True
    
    def process_user_input(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        
        context = context or {}
        user_id = context.get("user_id", "unknown")
        
        validation = self.plugin.validate_input(
            data=user_input,
            source=DataSource.USER_INPUT,
            context=context
        )
        
        if not validation.is_safe:
            logger.info(f"Blocked user input for user {user_id}: {validation.reason}")
            return {
                "safe": False,
                "data": None,
                "reason": validation.reason,
                "confidence": validation.confidence,
                "metadata": validation.metadata
            }
        
        enriched_input = self.plugin.enrich_safe_data(
            data=user_input,
            source=DataSource.USER_INPUT,
            context=context
        )
        
        similar_prompts = []
        if self.enable_vector_search:
            try:
                similar_prompts = search_similar_prompts(user_id, user_input, top_k=3)
            except Exception as e:
                logger.warning(f"Vector search failed: {e}")
        
        return {
            "safe": True,
            "data": enriched_input,
            "original": user_input,
            "similar_prompts": similar_prompts,
            "confidence": validation.confidence,
            "metadata": validation.metadata
        }
    
    def process_agent_response(self, response: str, original_prompt: Optional[str] = None,
                              context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        
        context = context or {}
        user_id = context.get("user_id", "unknown")
        
        validation = self.plugin.validate_response(
            response=response,
            original_prompt=original_prompt,
            context=context
        )
        
        if not validation.is_safe:
            logger.warning(f"Blocked agent response for user {user_id}: {validation.reason}")
            return {
                "safe": False,
                "data": None,
                "reason": validation.reason,
                "confidence": validation.confidence,
                "metadata": validation.metadata
            }
        
        return {
            "safe": True,
            "data": response,
            "confidence": validation.confidence,
            "metadata": validation.metadata
        }
    
    def process_rag_fetch(self, rag_data: Dict[str, Any],
                         context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        
        validation = self.plugin.process_rag_data(rag_data, context)
        
        if not validation.is_safe:
            logger.warning(f"Blocked RAG data: {validation.reason}")
            return {
                "safe": False,
                "data": None,
                "reason": validation.reason,
                "metadata": validation.metadata
            }
        
        if validation.metadata.get("warning") == "low_confidence":
            pass
        
        return {
            "safe": True,
            "data": rag_data,
            "confidence": validation.confidence,
            "metadata": validation.metadata
        }
    
    def process_mcp_data(self, mcp_data: Dict[str, Any],
                        context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        
        validation = self.plugin.process_mcp_data(mcp_data, context)
        
        if not validation.is_safe:
            logger.warning(f"Blocked MCP data: {validation.reason}")
            return {
                "safe": False,
                "data": None,
                "reason": validation.reason,
                "metadata": validation.metadata
            }
        
        return {
            "safe": True,
            "data": mcp_data,
            "confidence": validation.confidence,
            "metadata": validation.metadata
        }
    
    def store_conversation(self, user_id: str, prompt: str, response: str):
        """
        Store conversation in cache and vector DB
        
        Args:
            user_id: User identifier
            prompt: User prompt
            response: Agent response
        """
        if not self.enable_caching:
            return
        
        try:
            from db import cache_db
            cache_db.save_conversation(user_id, prompt, response)
        except Exception as e:
            logger.error(f"Failed to cache conversation: {e}")
        
        if self.enable_vector_search:
            try:
                add_to_vector_db(user_id, prompt, response)
            except Exception as e:
                logger.error(f"Failed to add to vector DB: {e}")


def create_middleware(config: Optional[Dict[str, Any]] = None) -> GuardianMiddleware:
   
    config = config or {}
    
    middleware = GuardianMiddleware()
    middleware.enable_logging = config.get("enable_logging", True)
    middleware.enable_caching = config.get("enable_caching", True)
    middleware.enable_vector_search = config.get("enable_vector_search", True)
    
    return middleware

