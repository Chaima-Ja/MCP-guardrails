"""
LLM Integration Package
Contains LLM clients and jailbreak detection
"""

from .llama_client import query_llama
from .jailbreak_detector import (
    analyze_with_fine_tuned_model,
    configure_fine_tuned_model,
    unload_model
)

__all__ = [
    "query_llama",
    "analyze_with_fine_tuned_model",
    "configure_fine_tuned_model",
    "unload_model",
]

