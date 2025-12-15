"""
Job recommendation utilities.

Provides domain detection, hybrid scoring, and job matching functionality.
"""

import json
import re
from datetime import datetime
from typing import Optional

import streamlit as st
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from .skills_extractor import extract_skills, load_spacy_model

# Configuration
DEFAULT_TAXONOMY_PATH = "job_taxonomy.json"
SEMANTIC_WEIGHT = 0.4  # Weight for semantic similarity
SKILL_WEIGHT = 0.6     # Weight for skill overlap (higher = more emphasis on skills)

# Domain detection keywords - used to identify resume's primary domain
DOMAIN_KEYWORDS = {
    "IT": [
        "python", "java", "javascript", "react", "node.js", "sql", "database", "api", "software", 
        "developer", "programming", "coding", "git", "docker", "kubernetes", "aws", "cloud",
        "machine learning", "deep learning", "tensorflow", "pytorch", "data science", "algorithm",
        "frontend", "backend", "full stack", "devops", "ci/cd", "agile", "scrum", "linux",
        "html", "css", "mongodb", "postgresql", "mysql", "rest api", "microservices",
        "computer science", "b.tech", "m.tech", "btech", "mtech", "software engineer",
        "web development", "mobile development", "android", "ios", "flutter", "react native"
    ],
    "Finance": [
        "accounting", "accountant", "tally", "gst", "tax", "taxation", "audit", "auditing",
        "financial", "finance", "book keeping", "bookkeeping", "accounts payable", "accounts receivable",
        "ledger", "journal", "balance sheet", "profit and loss", "p&l", "bank reconciliation",
        "chartered accountant", "ca", "cpa", "cma", "b.com", "bcom", "m.com", "mcom",
        "quickbooks", "sap", "erp", "invoicing", "budgeting", "forecasting", "valuation",
        "investment", "banking", "mutual fund", "stock", "equity", "financial analysis"
    ],
    "HR": [
        "human resources", "hr", "recruitment", "recruiting", "talent acquisition", "hiring",
        "onboarding", "employee relations", "payroll", "compensation", "benefits",
        "performance management", "training", "learning and development", "l&d",
        "hris", "workday", "successfactors", "bamboohr", "hr policy", "labor law",
        "employee engagement", "organizational development", "workforce planning"
    ],
    "Marketing": [
        "marketing", "digital marketing", "seo", "sem", "social media", "content",
        "advertising", "branding", "campaign", "google ads", "facebook ads", "analytics",
        "email marketing", "copywriting", "content writing", "blogging", "influencer",
        "market research", "brand management", "public relations", "pr", "communications"
    ],
    "Sales": [
        "sales", "business development", "lead generation", "crm", "salesforce",
        "account management", "client relationship", "negotiation", "revenue",
        "target", "quota", "pipeline", "prospecting", "cold calling", "closing deals"
    ],
    "Design": [
        "graphic design", "ui design", "ux design", "photoshop", "illustrator", "figma",
        "adobe", "sketch", "wireframe", "prototype", "visual design", "branding",
        "typography", "logo design", "creative", "art director", "design thinking"
    ],
    "Operations": [
        "operations", "supply chain", "logistics", "procurement", "inventory",
        "warehouse", "vendor management", "quality control", "process improvement",
        "six sigma", "lean", "manufacturing", "production", "facility management"
    ],
    "Administration": [
        "administrative", "admin", "office management", "secretary", "receptionist",
        "data entry", "filing", "scheduling", "correspondence", "front desk",
        "executive assistant", "personal assistant", "office coordinator"
    ],
    "Support": [
        "customer support", "customer service", "helpdesk", "technical support",
        "call center", "client support", "customer success", "customer experience",
        "ticket", "resolution", "escalation", "service desk"
    ],
    "Medical": [
        "nursing", "nurse", "patient care", "hospital", "healthcare", "medical",
        "clinical", "doctor", "physician", "pharmacy", "pharmacist", "lab technician",
        "radiology", "physiotherapy", "physiotherapist", "dental", "dentist",
        "mbbs", "bds", "gnm", "anm", "bsc nursing", "msc nursing", "bpt", "mpt",
        "bams", "bhms", "dmlt", "bmlt", "paramedical", "emergency", "icu", "ot",
        "surgery", "medicine", "diagnosis", "treatment", "vital signs", "injection",
        "medication", "pathology", "anatomy", "physiology", "microbiology",
        "health", "wellness", "rehabilitation", "therapy", "counseling"
    ],
    "Arts": [
        "painting", "drawing", "sculpture", "fine arts", "bfa", "mfa",
        "photography", "photographer", "videography", "video editing", "animation",
        "music", "musician", "singer", "vocalist", "instrument", "piano", "guitar",
        "dance", "dancer", "choreography", "classical dance", "bharatanatyam",
        "theatre", "acting", "actor", "drama", "performing arts",
        "interior design", "fashion design", "textile", "costume",
        "creative writing", "poetry", "literature", "art history", "curator",
        "gallery", "exhibition", "visual arts", "ceramics", "craft",
        "film making", "direction", "cinematography", "editing", "production"
    ],
    "Engineering": [
        # Civil Engineering
        "civil engineering", "civil engineer", "structural", "construction", "site engineer",
        "surveying", "autocad", "staad pro", "etabs", "revit", "primavera",
        "concrete", "steel structure", "foundation", "geotechnical", "transportation",
        "highway", "bridge", "quantity surveying", "estimation", "building",
        # Mechanical Engineering
        "mechanical engineering", "mechanical engineer", "solidworks", "catia", "creo",
        "thermodynamics", "fluid mechanics", "machine design", "manufacturing",
        "cnc", "hvac", "maintenance", "production", "tooling", "gd&t",
        "fea", "ansys", "cfd", "heat transfer", "piping", "plc",
        # Aerospace Engineering
        "aerospace", "aeronautical", "aircraft", "aviation", "avionics",
        "aerodynamics", "propulsion", "flight", "rocket", "spacecraft",
        "dgca", "airworthiness", "composites", "wind tunnel",
        # Automotive Engineering
        "automotive", "automobile", "vehicle", "powertrain", "chassis",
        "engine", "transmission", "ev", "electric vehicle", "battery",
        "crash testing", "vehicle dynamics", "can bus", "autosar",
        # General Engineering
        "b.e.", "be", "b.tech", "btech", "m.e.", "me", "m.tech", "mtech",
        "engineering", "engineer", "design engineer", "project engineer",
        "r&d", "simulation", "testing", "quality", "process improvement",
        "lean manufacturing", "six sigma", "kaizen", "iso", "robotics", "automation"
    ]
}


@st.cache_resource
def load_sbert_model(model_name: str = "all-MiniLM-L6-v2") -> SentenceTransformer:
    """Load and cache the Sentence Transformer model."""
    return SentenceTransformer(model_name)


def load_job_taxonomy(path: str = DEFAULT_TAXONOMY_PATH) -> list[dict]:
    """
    Load job taxonomy from JSON file.
    
    Args:
        path: Path to job taxonomy JSON file
        
    Returns:
        List of job dictionaries
    """
    try:
        with open(path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        st.warning(f"Job taxonomy file not found at {path}. Using empty taxonomy.")
        return []
    except json.JSONDecodeError:
        st.error(f"Invalid JSON in {path}. Please check the file format.")
        return []


def get_all_skills_from_taxonomy(jobs: list[dict]) -> list[str]:
    """
    Extract all unique skills from job taxonomy.
    
    Args:
        jobs: List of job dictionaries
        
    Returns:
        List of unique skills
    """
    all_skills = set()
    for job in jobs:
        skills = job.get("skills", [])
        all_skills.update([s.lower() for s in skills])
    return sorted(list(all_skills))


def detect_resume_domains(resume_text: str) -> dict[str, float]:
    """
    Detect the primary domain(s) of a resume based on keyword matching.
    
    Args:
        resume_text: Parsed resume text
        
    Returns:
        Dictionary mapping domain names to confidence scores (0-1)
    """
    if not resume_text:
        return {}
    
    text_lower = resume_text.lower()
    domain_scores = {}
    
    for domain, keywords in DOMAIN_KEYWORDS.items():
        # Count how many keywords from this domain appear in the resume
        matches = 0
        for keyword in keywords:
            # Use word boundary matching for accuracy
            pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
            if re.search(pattern, text_lower):
                matches += 1
        
        # Calculate score as percentage of keywords matched (normalized)
        if matches > 0:
            # Score based on number of matches, with diminishing returns
            score = min(1.0, matches / 5.0)  # Cap at 5 keywords for full score
            domain_scores[domain] = score
    
    return domain_scores


def get_relevant_domains(domain_scores: dict[str, float], threshold: float = 0.2) -> list[str]:
    """
    Get list of relevant domains above a confidence threshold.
    
    Args:
        domain_scores: Dictionary of domain scores
        threshold: Minimum score to consider a domain relevant
        
    Returns:
        List of relevant domain names, sorted by score descending
    """
    relevant = [(domain, score) for domain, score in domain_scores.items() if score >= threshold]
    relevant.sort(key=lambda x: x[1], reverse=True)
    return [domain for domain, _ in relevant]


def calculate_skill_overlap_score(resume_skills: set, job_skills: set) -> float:
    """
    Calculate skill overlap score between resume and job.
    
    Args:
        resume_skills: Set of skills from resume
        job_skills: Set of skills required for job
        
    Returns:
        Score between 0 and 1
    """
    if not job_skills:
        return 0.0
    
    matched = len(resume_skills & job_skills)
    total_job_skills = len(job_skills)
    
    # Score based on what percentage of job skills the candidate has
    return matched / total_job_skills


def recommend_jobs(resume_text: str, jobs: list[dict], top_k: int = 5) -> list[dict]:
    """
    Recommend jobs using domain filtering and hybrid scoring (semantic + skill overlap).
    
    This improved algorithm:
    1. Detects resume's primary domain(s) based on keywords
    2. Filters jobs to relevant domains (with fallback to all jobs)
    3. Uses hybrid scoring: skill_weight * skill_score + semantic_weight * semantic_score
    4. Returns top matches sorted by hybrid score
    
    Args:
        resume_text: Parsed resume text
        jobs: List of job dictionaries with title, description, skills, domain
        top_k: Number of top recommendations to return
        
    Returns:
        List of job recommendations with scores and skill analysis
    """
    if not resume_text or not jobs:
        return []
    
    model = load_sbert_model()
    
    # Step 1: Detect resume domains
    domain_scores = detect_resume_domains(resume_text)
    relevant_domains = get_relevant_domains(domain_scores, threshold=0.2)
    
    # Step 2: Filter jobs by domain (if domains detected)
    if relevant_domains:
        # Include jobs from relevant domains + jobs without domain specified
        filtered_jobs = [
            job for job in jobs 
            if job.get("domain") in relevant_domains or not job.get("domain")
        ]
        # If filtering results in too few jobs, include "Business" domain as fallback
        # since Business roles often overlap with multiple domains
        if len(filtered_jobs) < 3:
            business_jobs = [job for job in jobs if job.get("domain") == "Business"]
            filtered_jobs.extend(business_jobs)
        
        # If still too few, fall back to all jobs
        if len(filtered_jobs) < 3:
            filtered_jobs = jobs
    else:
        # No clear domain detected, use all jobs
        filtered_jobs = jobs
    
    # Step 3: Get all skills for extraction (from ALL jobs for comprehensive skill detection)
    all_skills = get_all_skills_from_taxonomy(jobs)
    resume_skills = set(extract_skills(resume_text, all_skills))
    
    # Step 4: Create embeddings for filtered jobs
    resume_embedding = model.encode([resume_text])
    job_texts = [f"{job['title']}. {job['description']}" for job in filtered_jobs]
    job_embeddings = model.encode(job_texts)
    
    # Calculate semantic similarities
    similarities = cosine_similarity(resume_embedding, job_embeddings)[0]
    
    # Step 5: Calculate hybrid scores and create recommendations
    recommendations = []
    for i, job in enumerate(filtered_jobs):
        job_skills = set([s.lower() for s in job.get("skills", [])])
        matched_skills = list(resume_skills & job_skills)
        missing_skills = list(job_skills - resume_skills)
        
        # Calculate component scores
        semantic_score = float(similarities[i])
        skill_score = calculate_skill_overlap_score(resume_skills, job_skills)
        
        # Hybrid score: weighted combination
        hybrid_score = (SKILL_WEIGHT * skill_score) + (SEMANTIC_WEIGHT * semantic_score)
        
        # Bonus for domain match
        job_domain = job.get("domain", "")
        if job_domain in relevant_domains:
            # Add small bonus for being in a detected domain
            domain_rank = relevant_domains.index(job_domain)
            domain_bonus = 0.1 * (1 - domain_rank * 0.2)  # Higher bonus for primary domain
            hybrid_score = min(1.0, hybrid_score + domain_bonus)
        
        recommendations.append({
            "title": job["title"],
            "description": job["description"],
            "score": hybrid_score,
            "semantic_score": semantic_score,
            "skill_score": skill_score,
            "matched_skills": sorted(matched_skills),
            "missing_skills": sorted(missing_skills),
            "domain": job_domain,
            "detected_domains": relevant_domains[:3] if relevant_domains else ["General"]
        })
    
    # Sort by hybrid score descending
    recommendations.sort(key=lambda x: x["score"], reverse=True)
    
    return recommendations[:top_k]


def get_upskilling_suggestions(recommendations: list[dict], top_n: int = 3) -> list[str]:
    """
    Get top missing skills across top recommendations for upskilling.
    
    Args:
        recommendations: List of job recommendations
        top_n: Number of top skills to suggest
        
    Returns:
        List of skill suggestions
    """
    skill_frequency = {}
    
    # Count frequency of missing skills in top-3 jobs
    for rec in recommendations[:3]:
        for skill in rec.get("missing_skills", []):
            skill_frequency[skill] = skill_frequency.get(skill, 0) + 1
    
    # Sort by frequency
    sorted_skills = sorted(skill_frequency.items(), key=lambda x: x[1], reverse=True)
    
    return [skill for skill, _ in sorted_skills[:top_n]]


def get_top_matching_sentences(resume_text: str, job_description: str, top_n: int = 3) -> list[str]:
    """
    Find sentences from resume that best match the job description.
    
    Args:
        resume_text: Resume text content
        job_description: Job description text
        top_n: Number of top sentences to return
        
    Returns:
        List of top matching sentences
    """
    nlp = load_spacy_model()
    if nlp is None:
        sentences = [s.strip() for s in resume_text.split('.') if len(s.strip()) > 20]
    else:
        doc = nlp(resume_text)
        sentences = [sent.text.strip() for sent in doc.sents if len(sent.text.strip()) > 20]
    
    if not sentences:
        return []
    
    model = load_sbert_model()
    
    job_embedding = model.encode([job_description])
    sentence_embeddings = model.encode(sentences)
    
    similarities = cosine_similarity(job_embedding, sentence_embeddings)[0]
    
    # Get top-n indices
    top_indices = similarities.argsort()[-top_n:][::-1]
    
    return [sentences[i] for i in top_indices if similarities[i] > 0.2]


def generate_report(resume_text: str, degree: Optional[str], years: Optional[int],
                    skills: list[str], projects: list[str], recommendations: list[dict]) -> dict:
    """
    Generate a JSON report with all extracted data and recommendations.
    
    Returns:
        Dictionary containing all resume analysis data
    """
    return {
        "analysis_timestamp": datetime.now().isoformat(),
        "resume_preview": resume_text[:500] + "..." if len(resume_text) > 500 else resume_text,
        "quick_profile": {
            "degree": degree,
            "years_of_experience": years,
            "skills_count": len(skills),
        },
        "extracted_skills": skills,
        "projects": projects,
        "recommendations": recommendations,
        "upskilling_suggestions": get_upskilling_suggestions(recommendations),
    }

