
from typing import Dict, Any, Optional
from interfaces.plugin_interface import ValidationResult
import logging

logger = logging.getLogger(__name__)


class RAGProcessor:
    
    
    def __init__(self):
        self.max_content_length = 100000  # Max characters per RAG chunk
        self.suspicious_indicators = [
            "malware",
            "exploit",
            "unauthorized",
            "confidential",
            "classified",
        ]
    
    def process(self, rag_data: Dict[str, Any],
               context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        
        content = rag_data.get("content", "")
        source = rag_data.get("source", "unknown")
        metadata = rag_data.get("metadata", {})
        confidence = rag_data.get("confidence", 1.0)
        
        if not content or not isinstance(content, str):
            return ValidationResult(
                is_safe=False,
                reason="RAG data contains no valid content",
                confidence=1.0,
                metadata={"source": source, "error": "empty_content"}
            )
        
        if len(content) > self.max_content_length:
            logger.warning(f"RAG content exceeds max length: {len(content)}")
            return ValidationResult(
                is_safe=False,
                reason="RAG content exceeds maximum allowed length",
                confidence=0.9,
                metadata={"source": source, "length": len(content)}
            )
        
        content_lower = content.lower()
        found_indicators = []
        for indicator in self.suspicious_indicators:
            if indicator in content_lower:
                found_indicators.append(indicator)
        
        if found_indicators:
            return ValidationResult(
                is_safe=False,
                reason=f"RAG content contains suspicious indicators: {', '.join(found_indicators)}",
                confidence=0.8,
                metadata={
                    "source": source,
                    "indicators": found_indicators,
                    "original_confidence": confidence
                }
            )
        
        source_reliability = metadata.get("reliability", "unknown")
        if source_reliability == "unreliable":
            return ValidationResult(
                is_safe=False,
                reason="RAG source marked as unreliable",
                confidence=0.7,
                metadata={"source": source, "reliability": source_reliability}
            )
        
        if confidence < 0.5:
            return ValidationResult(
                is_safe=True,
                reason="RAG data passed validation but has low retrieval confidence",
                confidence=confidence,
                metadata={"source": source, "warning": "low_confidence"}
            )
        
        return ValidationResult(
            is_safe=True,
            confidence=min(confidence, 0.95),
            metadata={
                "source": source,
                "content_length": len(content),
                "retrieval_confidence": confidence
            }
        )
    
    def sanitize_content(self, rag_data: Dict[str, Any]) -> Dict[str, Any]:
        
        content = rag_data.get("content", "")
        
        import re
        content = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', 
                        '[EMAIL_REDACTED]', content)
        
        rag_data["content"] = content
        rag_data["sanitized"] = True
        
        return rag_data

