"""
Utilities package for Smart AI Model Hub.

Contains shared utilities for parsing, extraction, recommendations, and authentication.
"""

from .common import (
    clean_text,
    escape_html,
    render_custom_css,
    render_hub_css
)
from .resume_parser import (
    parse_resume,
    parse_resume_from_pdf,
    parse_resume_from_docx,
    parse_resume_from_text,
    parse_resume_from_image
)
from .skills_extractor import (
    extract_skills,
    extract_years_experience,
    extract_degree,
    extract_projects,
    detect_language
)
from .job_recommender import (
    load_job_taxonomy,
    get_all_skills_from_taxonomy,
    detect_resume_domains,
    get_relevant_domains,
    calculate_skill_overlap_score,
    recommend_jobs,
    get_upskilling_suggestions,
    get_top_matching_sentences,
    generate_report
)
from .auth import (
    register_user,
    authenticate_user,
    track_page_visit,
    get_all_users,
    update_user,
    delete_user,
    get_analytics_summary
)

__all__ = [
    # Common
    "clean_text",
    "escape_html",
    "render_custom_css",
    "render_hub_css",
    # Parsing
    "parse_resume",
    "parse_resume_from_pdf",
    "parse_resume_from_docx",
    "parse_resume_from_text",
    "parse_resume_from_image",
    # Extraction
    "extract_skills",
    "extract_years_experience",
    "extract_degree",
    "extract_projects",
    "detect_language",
    # Recommendation
    "load_job_taxonomy",
    "get_all_skills_from_taxonomy",
    "detect_resume_domains",
    "get_relevant_domains",
    "calculate_skill_overlap_score",
    "recommend_jobs",
    "get_upskilling_suggestions",
    "get_top_matching_sentences",
    "generate_report",
    # Authentication
    "register_user",
    "authenticate_user",
    "track_page_visit",
    "get_all_users",
    "update_user",
    "delete_user",
    "get_analytics_summary"
]

