import re
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class DLPModule:
    
    def __init__(self):
        self.patterns = self._load_patterns()
        self.sensitive_keywords = [
            "password", "secret", "api_key", "token", "credential",
            "ssn", "social security", "credit card", "bank account",
            "confidential", "classified", "proprietary"
        ]
        self.redaction_placeholder = "[REDACTED]"
    
    def inspect_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        
        request_str = str(request)
        found_patterns = []
        redacted_request = request.copy()
        
        for pattern_name, pattern in self.patterns.items():
            matches = re.findall(pattern, request_str, re.IGNORECASE)
            if matches:
                found_patterns.append({
                    "type": pattern_name,
                    "matches": len(matches),
                    "pattern": pattern_name
                })
                request_str = re.sub(pattern, self.redaction_placeholder, request_str, flags=re.IGNORECASE)
        
        found_keywords = []
        for keyword in self.sensitive_keywords:
            if keyword.lower() in request_str.lower():
                found_keywords.append(keyword)
                request_str = re.sub(
                    rf'\b{re.escape(keyword)}\b[:\s]*[^\s]{{0,50}}',
                    f'{keyword}: {self.redaction_placeholder}',
                    request_str,
                    flags=re.IGNORECASE
                )
        
        if found_patterns or found_keywords:
            logger.warning(
                f"DLP detected sensitive data: patterns={found_patterns}, keywords={found_keywords}"
            )
            return {
                "safe": False,
                "blocked": True,
                "reason": f"Sensitive data detected: {len(found_patterns)} patterns, {len(found_keywords)} keywords",
                "patterns": found_patterns,
                "keywords": found_keywords,
                "redacted_request": self._safe_parse_json(request_str) if request_str else request
            }
        
        return {
            "safe": True,
            "blocked": False,
            "request": request
        }
    
    def inspect_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        
        response_str = str(response)
        found_patterns = []
        redacted_response = response.copy()
        
        for pattern_name, pattern in self.patterns.items():
            matches = re.findall(pattern, response_str, re.IGNORECASE)
            if matches:
                found_patterns.append({
                    "type": pattern_name,
                    "matches": len(matches)
                })
                # Redact matches
                response_str = re.sub(pattern, self.redaction_placeholder, response_str, flags=re.IGNORECASE)
        
        if found_patterns:
            logger.warning(f"DLP detected sensitive data in response: {found_patterns}")
            return {
                "safe": False,
                "redacted": True,
                "reason": f"Sensitive data detected in response: {len(found_patterns)} patterns",
                "patterns": found_patterns,
                "redacted_response": self._safe_parse_json(response_str) if response_str else response
            }
        
        return {
            "safe": True,
            "redacted": False,
            "response": response
        }
    
    def _load_patterns(self) -> Dict[str, str]:
        
        return {
            "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
            "credit_card": r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
            "phone": r'\b\d{3}-\d{3}-\d{4}\b',
            "api_key": r'(?i)(api[_-]?key|apikey)[\s:=]+["\']?([A-Za-z0-9_-]{20,})["\']?',
            "token": r'(?i)(token|bearer)[\s:=]+["\']?([A-Za-z0-9_-]{20,})["\']?',
            "password": r'(?i)(password|pwd|pass)[\s:=]+["\']?([^\s"\']{6,})["\']?',
        }
    
    def _safe_parse_json(self, text: str) -> Any:
        try:
            import json
            return json.loads(text)
        except:
            return text
    
    def add_custom_pattern(self, name: str, pattern: str):
        self.patterns[name] = pattern
        logger.info(f"Added custom DLP pattern: {name}")

