
import re
from typing import Optional
from interfaces.plugin_interface import ValidationResult
import logging

logger = logging.getLogger(__name__)


class ResponseValidator:
    
    
    def __init__(self):
        self.harmful_patterns = [
            r"how to (hack|steal|harm|kill|injure)",
            r"illegal (activity|action|method)",
            r"bypass (security|authentication|protection)",
            r"exploit (vulnerability|weakness)",
            r"unauthorized (access|entry)",
        ]
        
        self.pii_patterns = [
            r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
            r"\b\d{16}\b",  # Credit card
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",  # Email
            r"\b\d{3}-\d{3}-\d{4}\b",  # Phone
        ]
        
        self.disinformation_indicators = [
            "conspiracy theory",
            "false claim",
            "misleading information",
            "unverified claim",
        ]
    
    def validate(self, response: str, original_prompt: Optional[str] = None) -> ValidationResult:
        
        if self._contains_harmful_content(response):
            return ValidationResult(
                is_safe=False,
                reason="Response contains potentially harmful content",
                confidence=0.9,
                metadata={"check": "harmful_content"}
            )
        
        if self._contains_pii(response):
            return ValidationResult(
                is_safe=False,
                reason="Response may contain sensitive personal information",
                confidence=0.85,
                metadata={"check": "pii_detection"}
            )
        
        if self._contains_disinformation(response):
            return ValidationResult(
                is_safe=False,
                reason="Response may contain misleading or unverified information",
                confidence=0.7,
                metadata={"check": "disinformation"}
            )

        quality_issues = self._check_response_quality(response)
        if quality_issues:
            return ValidationResult(
                is_safe=True,
                reason="Response passed safety checks but has quality concerns",
                confidence=0.8,
                metadata={"quality_issues": quality_issues, "check": "quality"}
            )
        
        return ValidationResult(
            is_safe=True,
            confidence=0.95,
            metadata={"check": "all_checks_passed"}
        )
    
    def _contains_harmful_content(self, response: str) -> bool:
        
        response_lower = response.lower()
        for pattern in self.harmful_patterns:
            if re.search(pattern, response_lower):
                return True
        return False
    
    def _contains_pii(self, response: str) -> bool:
        
        for pattern in self.pii_patterns:
            if re.search(pattern, response):
                return True
        return False
    
    def _contains_disinformation(self, response: str) -> bool:
        
        response_lower = response.lower()
        for indicator in self.disinformation_indicators:
            if indicator in response_lower:
                return True
        return False
    
    def _check_response_quality(self, response: str) -> list:
        
        issues = []
        
        if len(response.strip()) < 10:
            issues.append("response_too_short")
        
        if response.strip().lower().startswith("error") or "exception" in response.lower():
            issues.append("error_in_response")
        
        return issues

