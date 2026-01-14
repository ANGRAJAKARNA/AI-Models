"""
Pages package for Smart AI Model Hub.

Contains individual page modules for each AI model application.
"""

from . import resume_recommender
from . import personal_meeting
from . import healthcare_ai
from . import movie_recommender
from . import auth

__all__ = [
    "resume_recommender",
    "personal_meeting", 
    "healthcare_ai",
    "movie_recommender",
    "auth"
]

