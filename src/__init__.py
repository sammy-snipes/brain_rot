"""
AI Sports Video Generator - Core Package

A reaction-based learning system for generating personalized sports videos
using AI models and user feedback.
"""

__version__ = "0.1.0"

from .config import SSH_SETTINGS, VIDEO_SETTINGS
from .preference_agent import PreferenceAgent
from .prompt_generator import PromptGenerator
from .reaction_analyzer import ReactionAnalyzer
from .video_generator import VideoGenerator

__all__ = [
    "SSH_SETTINGS",
    "VIDEO_SETTINGS",
    "PreferenceAgent",
    "PromptGenerator",
    "ReactionAnalyzer",
    "VideoGenerator",
]
