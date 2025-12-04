"""
Guardian Middleware Package
Contains middleware and adapters for different AI platforms
"""

from .guardian_middleware import GuardianMiddleware, create_middleware
from .claude_desktop_adapter import ClaudeDesktopAdapter
from .copilot_adapter import CopilotAdapter

__all__ = [
    "GuardianMiddleware",
    "create_middleware",
    "ClaudeDesktopAdapter",
    "CopilotAdapter",
]

