
from typing import Dict, Any, Optional
from interfaces.plugin_interface import (
    GuardianPlugin, DataSource, ValidationResult
)
from plugins_policies_referee import validators, preprocess
from plugins.response_validator import ResponseValidator
from plugins.rag_processor import RAGProcessor
from plugins.mcp_processor import MCPProcessor
from db import core_db, cache_db, rate_limiter
from db.vector_db import add_to_vector_db, search_similar_prompts
from llm.jailbreak_detector import analyze_with_fine_tuned_model
import logging

logger = logging.getLogger(__name__)


class GuardianPluginImpl(GuardianPlugin):
    
    
    def __init__(self):
        self.response_validator = ResponseValidator()
        self.rag_processor = RAGProcessor()
        self.mcp_processor = MCPProcessor()
    
    def validate_input(self, data: str, source: DataSource,
                      context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        
        context = context or {}
        user_id = context.get("user_id", "unknown")
        
        if source == DataSource.USER_INPUT:
            if rate_limiter.is_rate_limited(user_id):
                return ValidationResult(
                    is_safe=False,
                    reason="Rate limit exceeded",
                    confidence=1.0,
                    metadata={"error_code": "RATE_LIMIT", "validation_stage": "rate_limiting"}
                )
        
        validation_result = validators.validate_prompt(data)
        
        if validation_result == 1:  # Malicious - Block immediately
            core_db.log_prompt(
                user_id=user_id,
                prompt=data,
                blocked=True,
                reason="Rule-based validation failed"
            )
            
            return ValidationResult(
                is_safe=False,
                reason="Prompt violates safety guidelines",
                confidence=1.0,
                metadata={
                    "validation_type": "rule_based",
                    "source": source.value,
                    "validation_stage": "rule_based_validation"
                }
            )
        
        logger.info(f"Rule-based validation passed for user {user_id}, checking with fine-tuned model")
        
        fine_tuned_analysis = analyze_with_fine_tuned_model(data)
        
        if not fine_tuned_analysis["is_safe"]:
            logger.warning(
                f"Fine-tuned model detected jailbreak for user {user_id}: "
                f"{fine_tuned_analysis['reason']}"
            )
            
            core_db.log_prompt(
                user_id=user_id,
                prompt=data,
                blocked=True,
                reason=f"Fine-tuned model detected jailbreak: {fine_tuned_analysis['reason']}"
            )
            
            return ValidationResult(
                is_safe=False,
                reason=f"Sophisticated jailbreak detected: {fine_tuned_analysis['reason']}",
                confidence=fine_tuned_analysis["confidence"],
                metadata={
                    "validation_type": "fine_tuned_model",
                    "source": source.value,
                    "validation_stage": "fine_tuned_model_analysis",
                    "model_confidence": fine_tuned_analysis["confidence"],
                    "model_reason": fine_tuned_analysis["reason"]
                }
            )
        
        logger.info(
            f"Prompt passed all validations for user {user_id} "
            f"(rule-based + fine-tuned model, confidence: {fine_tuned_analysis['confidence']})"
        )
        
        core_db.log_prompt(
            user_id=user_id,
            prompt=data,
            blocked=False
        )
        
        return ValidationResult(
            is_safe=True,
            confidence=fine_tuned_analysis["confidence"],
            metadata={
                "validation_type": "rule_based_and_fine_tuned",
                "source": source.value,
                "validation_stage": "all_checks_passed",
                "rule_based": "passed",
                "fine_tuned_model": "passed",
                "model_confidence": fine_tuned_analysis["confidence"]
            }
        )
    
    def validate_response(self, response: str, original_prompt: Optional[str] = None,
                         context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        
        context = context or {}
        user_id = context.get("user_id", "unknown")
        
        result = self.response_validator.validate(response, original_prompt)
        
        if not result.is_safe:
            logger.warning(f"Unsafe response blocked for user {user_id}: {result.reason}")
            core_db.log_response(
                user_id=user_id,
                response=response,
                blocked=True,
                reason=result.reason
            )
        
        return result
    
    def process_rag_data(self, rag_data: Dict[str, Any],
                        context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        
        return self.rag_processor.process(rag_data, context)
    
    def process_mcp_data(self, mcp_data: Dict[str, Any],
                        context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        
        return self.mcp_processor.process(mcp_data, context)
    
    def enrich_safe_data(self, data: str, source: DataSource,
                        context: Optional[Dict[str, Any]] = None) -> str:
        
        if source == DataSource.USER_INPUT:
            return preprocess.add_system_instructions(data)
        
        return data

