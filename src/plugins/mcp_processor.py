
from typing import Dict, Any, Optional, List
from interfaces.plugin_interface import ValidationResult
import logging
import json

logger = logging.getLogger(__name__)


class MCPProcessor:

    
    def __init__(self):
        self.allowed_mcp_sources = []
        self.blocked_mcp_sources = []
        self.max_payload_size = 10 * 1024 * 1024
    
    def process(self, mcp_data: Dict[str, Any],
               context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        
        method = mcp_data.get("method", "")
        params = mcp_data.get("params", {})
        result = mcp_data.get("result")
        source = mcp_data.get("source", "unknown")
        
        if self.blocked_mcp_sources and source in self.blocked_mcp_sources:
            return ValidationResult(
                is_safe=False,
                reason=f"MCP source '{source}' is blocked",
                confidence=1.0,
                metadata={"source": source, "method": method}
            )
        
        if self.allowed_mcp_sources and source not in self.allowed_mcp_sources:
            return ValidationResult(
                is_safe=False,
                reason=f"MCP source '{source}' is not in allowed list",
                confidence=0.9,
                metadata={"source": source, "method": method}
            )
        
        if not method or not isinstance(method, str):
            return ValidationResult(
                is_safe=False,
                reason="Invalid MCP method name",
                confidence=1.0,
                metadata={"source": source}
            )
        
        dangerous_methods = ["execute", "delete", "modify", "override"]
        if any(dm in method.lower() for dm in dangerous_methods):
            return ValidationResult(
                is_safe=False,
                reason=f"MCP method '{method}' may be dangerous",
                confidence=0.85,
                metadata={"source": source, "method": method}
            )
        
        payload_str = json.dumps(mcp_data)
        if len(payload_str) > self.max_payload_size:
            return ValidationResult(
                is_safe=False,
                reason="MCP payload exceeds maximum size",
                confidence=1.0,
                metadata={"source": source, "size": len(payload_str)}
            )
        
        if result is not None:
            result_validation = self._validate_mcp_result(result, source, method)
            if not result_validation.is_safe:
                return result_validation
        
        if params:
            params_validation = self._validate_mcp_params(params, source, method)
            if not params_validation.is_safe:
                return params_validation
        
        return ValidationResult(
            is_safe=True,
            confidence=0.9,
            metadata={
                "source": source,
                "method": method,
                "has_result": result is not None
            }
        )
    
    def _validate_mcp_result(self, result: Any, source: str, method: str) -> ValidationResult:
        
        if isinstance(result, str):
            result_lower = result.lower()
            suspicious_terms = ["error", "exception", "unauthorized", "forbidden"]
            if any(term in result_lower for term in suspicious_terms):
                return ValidationResult(
                    is_safe=False,
                    reason=f"MCP result contains suspicious content",
                    confidence=0.7,
                    metadata={"source": source, "method": method}
                )
        
        return ValidationResult(is_safe=True, confidence=0.9)
    
    def _validate_mcp_params(self, params: Dict[str, Any], source: str, method: str) -> ValidationResult:
        
        dangerous_params = ["password", "token", "secret", "key"]
        for param_key in params.keys():
            if any(dp in param_key.lower() for dp in dangerous_params):
                logger.warning(f"Dangerous parameter detected in MCP call: {param_key}")
                return ValidationResult(
                    is_safe=False,
                    reason=f"MCP parameters contain sensitive fields",
                    confidence=0.8,
                    metadata={"source": source, "method": method, "param": param_key}
                )
        
        return ValidationResult(is_safe=True, confidence=0.9)
    
    def configure_allowed_sources(self, sources: List[str]):
        
        self.allowed_mcp_sources = sources
    
    def configure_blocked_sources(self, sources: List[str]):
        
        self.blocked_mcp_sources = sources

