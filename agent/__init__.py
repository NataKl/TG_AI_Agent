"""
AI Agent Package
Локальный AI-агент с расширенными возможностями
"""

__version__ = "1.0.0"
__author__ = "AI Agent Team"

from agent.agent import create_agent, AIAgent
from agent.tools import create_tools

__all__ = ["create_agent", "AIAgent", "create_tools"]
