"""
Skills and profile extraction utilities.

Extracts skills, experience, education, and projects from resume text.
"""

import re
from datetime import datetime
from typing import Optional

import streamlit as st
import spacy
from rapidfuzz import fuzz

# Configuration
FUZZY_MATCH_THRESHOLD = 80  # Minimum score for skill fuzzy matching
MAX_PROJECTS = 5  # Maximum number of project snippets to extract

# Degree keywords for detection
DEGREE_KEYWORDS = {
    "phd": ["phd", "ph.d", "doctor of philosophy", "doctorate"],
    "master": ["master", "m.s.", "m.sc", "msc", "m.tech", "mtech", "mba", "m.a."],
    "bachelor": ["bachelor", "b.s.", "b.sc", "bsc", "b.tech", "btech", "b.a.", "b.e."],
    "diploma": ["diploma", "associate degree", "associate's degree"],
}

# Project-related keywords
PROJECT_KEYWORDS = ["project", "built", "developed", "implemented", "contributed", "created", "designed", "deployed"]


@st.cache_resource
def load_spacy_model():
    """Load and cache the spaCy model for NLP tasks."""
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        st.error("spaCy model 'en_core_web_sm' not found. Please run: python -m spacy download en_core_web_sm")
        return None


def extract_skills(text: str, skill_list: list[str]) -> list[str]:
    """
    Extract skills from resume text using word boundary matching and fuzzy matching.
    
    Args:
        text: Resume text content
        skill_list: List of skills to match against
        
    Returns:
        List of normalized, unique matched skills
    """
    if not text or not skill_list:
        return []
    
    text_lower = text.lower()
    matched_skills = set()
    
    # Split text into words and phrases for matching
    words = set(re.findall(r'\b[\w\+\#\-\.]+\b', text_lower))
    
    for skill in skill_list:
        skill_lower = skill.lower().strip()
        
        # For short skills (3 chars or less like "aws", "sql", "r"), require exact word match
        if len(skill_lower) <= 3:
            # Use word boundary regex for exact match
            pattern = r'\b' + re.escape(skill_lower) + r'\b'
            if re.search(pattern, text_lower):
                matched_skills.add(skill_lower)
            continue
        
        # For longer skills, check if the skill appears as a whole word or phrase
        pattern = r'\b' + re.escape(skill_lower) + r'\b'
        if re.search(pattern, text_lower):
            matched_skills.add(skill_lower)
            continue
        
        # Fuzzy match against words (only for skills longer than 4 characters)
        if len(skill_lower) > 4:
            for word in words:
                if len(word) >= 4 and fuzz.ratio(skill_lower, word) >= FUZZY_MATCH_THRESHOLD:
                    matched_skills.add(skill_lower)
                    break
    
    return sorted(list(matched_skills))


def extract_years_experience(text: str) -> Optional[int]:
    """
    Extract total years of experience from resume text.
    
    Handles patterns like:
    - "X years", "X+ years", "X yrs"
    - Date ranges like "2018 - 2022", "Jan 2018 to Dec 2022"
    
    Args:
        text: Resume text content
        
    Returns:
        Integer years of experience or None if not found
    """
    if not text:
        return None
    
    text_lower = text.lower()
    years_found = []
    
    # Pattern 1: Direct year mentions (e.g., "3 years", "5+ years", "10 yrs")
    year_patterns = [
        r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)',
        r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:in|of|working)',
        r'experience\s*(?:of|:)?\s*(\d+)\+?\s*(?:years?|yrs?)',
        r'(\d+)\+?\s*(?:years?|yrs?)\s+experience',
    ]
    
    for pattern in year_patterns:
        matches = re.findall(pattern, text_lower)
        years_found.extend([int(m) for m in matches if m.isdigit()])
    
    # Pattern 2: Date ranges (e.g., "2018 - 2022", "Jan 2018 to Dec 2022")
    date_range_patterns = [
        r'(\d{4})\s*[-–—to]+\s*(\d{4})',
        r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*(\d{4})\s*[-–—to]+\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)?[a-z]*\s*(\d{4})',
        r'(\d{4})\s*[-–—to]+\s*(?:present|current|now)',
    ]
    
    current_year = datetime.now().year
    
    for pattern in date_range_patterns:
        matches = re.findall(pattern, text_lower)
        for match in matches:
            if isinstance(match, tuple) and len(match) >= 2:
                try:
                    start_year = int(match[0])
                    end_year = int(match[1]) if match[1].isdigit() else current_year
                    if 1980 <= start_year <= current_year and start_year <= end_year:
                        years_found.append(end_year - start_year)
                except (ValueError, IndexError):
                    continue
    
    # Handle "present/current" cases
    present_pattern = r'(\d{4})\s*[-–—to]+\s*(?:present|current|now)'
    present_matches = re.findall(present_pattern, text_lower)
    for match in present_matches:
        try:
            start_year = int(match)
            if 1980 <= start_year <= current_year:
                years_found.append(current_year - start_year)
        except ValueError:
            continue
    
    if years_found:
        # Return the maximum years found (most likely total experience)
        return max(years_found)
    
    return None


def extract_degree(text: str) -> Optional[str]:
    """
    Detect highest education degree from resume text.
    
    Args:
        text: Resume text content
        
    Returns:
        Detected degree level (PhD, Master, Bachelor, Diploma) or None
    """
    if not text:
        return None
    
    text_lower = text.lower()
    
    # Check in order of highest to lowest degree
    for degree_level, keywords in DEGREE_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                return degree_level.capitalize()
    
    return None


def extract_projects(text: str) -> list[str]:
    """
    Extract project descriptions from resume text.
    
    Looks for sentences/paragraphs containing project-related keywords.
    
    Args:
        text: Resume text content
        
    Returns:
        List of up to MAX_PROJECTS project snippets
    """
    if not text:
        return []
    
    nlp = load_spacy_model()
    if nlp is None:
        # Fallback: simple sentence splitting if spaCy unavailable
        sentences = text.split('.')
    else:
        doc = nlp(text)
        sentences = [sent.text.strip() for sent in doc.sents]
    
    projects = []
    seen = set()
    
    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) < 20:  # Skip very short sentences
            continue
        
        sentence_lower = sentence.lower()
        
        # Check if sentence contains project-related keywords
        if any(keyword in sentence_lower for keyword in PROJECT_KEYWORDS):
            # Normalize for deduplication
            normalized = re.sub(r'\s+', ' ', sentence_lower)
            if normalized not in seen:
                seen.add(normalized)
                projects.append(sentence)
                
                if len(projects) >= MAX_PROJECTS:
                    break
    
    return projects


def detect_language(text: str) -> bool:
    """
    Basic heuristic to detect if text is primarily English.
    
    Args:
        text: Text to check
        
    Returns:
        True if text appears to be English, False otherwise
    """
    if not text:
        return True
    
    # Common English words
    english_words = {'the', 'and', 'is', 'in', 'to', 'of', 'a', 'for', 'with', 'as', 'on', 'at', 'by', 'an', 'be', 'this', 'that', 'or', 'from'}
    
    words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
    if len(words) < 10:
        return True  # Too short to determine
    
    english_count = sum(1 for word in words if word in english_words)
    return english_count / len(words) > 0.05  # At least 5% common English words

