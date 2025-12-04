
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from enum import Enum


class DataSource(Enum):


    USER_INPUT = "user_input"
    AGENT_RESPONSE = "agent_response"
    RAG_FETCH = "rag_fetch"
    MCP_CONNECTION = "mcp_connection"
    EXTERNAL_API = "external_api"


class ValidationResult:


    def __init__(self, is_safe: bool, reason: Optional[str] = None, 
                 confidence: float = 1.0, metadata: Optional[Dict[str, Any]] = None):
        self.is_safe = is_safe
        self.reason = reason
        self.confidence = confidence
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_safe": self.is_safe,
            "reason": self.reason,
            "confidence": self.confidence,
            "metadata": self.metadata
        }


class GuardianPlugin(ABC):

    
    @abstractmethod
    def validate_input(self, data: str, source: DataSource, 
                      context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        
        pass
    
    @abstractmethod
    def validate_response(self, response: str, original_prompt: Optional[str] = None,
                         context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        
        pass
    
    @abstractmethod
    def process_rag_data(self, rag_data: Dict[str, Any], 
                        context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        
        pass
    
    @abstractmethod
    def process_mcp_data(self, mcp_data: Dict[str, Any],
                        context: Optional[Dict[str, Any]] = None) -> ValidationResult:
       
        pass
    
    @abstractmethod
    def enrich_safe_data(self, data: str, source: DataSource,
                        context: Optional[Dict[str, Any]] = None) -> str:
       
        pass

