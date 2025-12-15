"""
Pages package for Smart AI Model Hub.

Contains individual page modules for each AI model application.
"""

from . import resume_recommender
from . import finance_ai
from . import healthcare_ai
from . import movie_recommender
from . import auth

__all__ = [
    "resume_recommender",
    "finance_ai", 
    "healthcare_ai",
    "movie_recommender",
    "auth"
]

