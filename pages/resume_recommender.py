"""
CareerMatch AI - Resume Recommender Page.

Upload resumes and get AI-powered job recommendations based on skills and experience.
"""

import json
import streamlit as st

from utils.common import render_custom_css, escape_html, clean_text
from utils.resume_parser import parse_resume, is_ocr_available
from utils.skills_extractor import (
    extract_skills,
    extract_years_experience,
    extract_degree,
    extract_projects,
    detect_language
)
from utils.job_recommender import (
    load_job_taxonomy,
    get_all_skills_from_taxonomy,
    recommend_jobs,
    get_upskilling_suggestions,
    get_top_matching_sentences,
    generate_report
)
from utils.ats_analyzer import calculate_ats_score
from utils.salary_estimator import estimate_salary_range, format_salary_display, get_salary_insights
from utils.analytics import (
    calculate_profile_strength,
    analyze_skill_gaps,
    get_market_insights,
    generate_improvement_roadmap,
    calculate_competitiveness_score
)

# Configuration
SAMPLE_RESUME_PATH = "utils/sample_resumes/resume_sample_1.txt"
MIN_RESUME_LENGTH = 50
MAX_PREVIEW_LENGTH = 2000


def render_skill_pills(skills: list[str], pill_class: str = "skill-pill") -> str:
    """Generate HTML for skill pills."""
    pills = "".join([f'<span class="{pill_class}">{escape_html(skill)}</span>' for skill in skills])
    return f'<div style="margin: 10px 0;">{pills}</div>'


def render_job_card(job: dict, show_explanation: bool = False, resume_text: str = "") -> None:
    """Render a job recommendation card - Teal Professional Theme."""
    score_pct = int(job["score"] * 100)
    title = escape_html(job['title'])
    description = escape_html(job['description'])
    domain = escape_html(job.get('domain', 'General'))
    
    # Domain badge color based on category - Teal theme variations
    domain_colors = {
        "IT": "#00a99d", "Finance": "#006666", "HR": "#008b8b",
        "Marketing": "#00c9b7", "Sales": "#004d4d", "Design": "#20b2aa",
        "Operations": "#00897b", "Administration": "#26a69a",
        "Support": "#4db6ac", "Business": "#00796b",
        "Medical": "#009688", "Arts": "#00bfa5", "Engineering": "#00695c"
    }
    domain_color = domain_colors.get(domain, "#00a99d")
    
    st.markdown(f"""
    <div class="job-card">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span class="job-title">{title}</span>
                <span style="background: {domain_color}; color: white; padding: 3px 10px; border-radius: 12px; font-size: 0.75rem; font-weight: 500;">{domain}</span>
            </div>
            <span class="job-score">Match: {score_pct}%</span>
        </div>
        <p class="job-description">{description}</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if job["matched_skills"]:
            st.markdown("**✅ Matched Skills:**")
            st.markdown(render_skill_pills(job["matched_skills"], "skill-pill skill-pill-matched"), unsafe_allow_html=True)
        else:
            st.markdown("*No directly matched skills*")
    
    with col2:
        if job["missing_skills"]:
            st.markdown("**📚 Skills to Learn:**")
            st.markdown(render_skill_pills(job["missing_skills"][:5], "skill-pill skill-pill-missing"), unsafe_allow_html=True)
    
    # Explanation section
    if show_explanation and resume_text:
        with st.expander("🔍 Why this recommendation?"):
            matching_sentences = get_top_matching_sentences(resume_text, job["description"])
            if matching_sentences:
                st.markdown("**Top matching parts of your resume:**")
                for i, sent in enumerate(matching_sentences, 1):
                    st.markdown(f'<div class="project-snippet">{i}. {escape_html(sent)}</div>', unsafe_allow_html=True)
            else:
                st.info("Match based on overall semantic similarity of your resume content.")


def render_landing_page():
    """Render the landing/intro page for resume recommender - Teal Professional Theme."""
    
    # Custom CSS for landing page - Teal/White Professional Theme
    st.markdown("""
    <style>
        /* ============================================
           LANDING PAGE - TEAL PROFESSIONAL THEME
        ============================================ */
        
        /* Page background */
        .stApp {
            background: linear-gradient(180deg, #ffffff 0%, #f8fafc 50%, #e0f7f7 100%);
        }
        
        /* Hero section */
        .hero-container {
            text-align: center;
            padding: 80px 40px;
            background: linear-gradient(135deg, #00a99d 0%, #006666 50%, #004d4d 100%);
            border-radius: 24px;
            margin-bottom: 50px;
            box-shadow: 0 25px 80px rgba(0, 102, 102, 0.3);
            position: relative;
            overflow: hidden;
        }
        
        .hero-container::before {
            content: '';
            position: absolute;
            top: -50%;
            right: -20%;
            width: 400px;
            height: 400px;
            background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
            pointer-events: none;
        }
        
        .hero-container::after {
            content: '';
            position: absolute;
            bottom: -30%;
            left: -10%;
            width: 300px;
            height: 300px;
            background: radial-gradient(circle, rgba(255,255,255,0.08) 0%, transparent 70%);
            pointer-events: none;
        }
        
        .hero-badge {
            display: inline-block;
            background: rgba(255,255,255,0.2);
            color: white;
            padding: 8px 20px;
            border-radius: 30px;
            font-size: 0.9rem;
            font-weight: 500;
            margin-bottom: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.3);
        }
        
        .hero-title {
            font-size: 3.2rem;
            font-weight: 800;
            color: white;
            margin-bottom: 20px;
            text-shadow: 0 2px 10px rgba(0,0,0,0.2);
            letter-spacing: -0.5px;
        }
        
        .hero-subtitle {
            font-size: 1.25rem;
            color: rgba(255,255,255,0.9);
            margin-bottom: 40px;
            max-width: 650px;
            margin-left: auto;
            margin-right: auto;
            line-height: 1.7;
        }
        
        .hero-stats {
            display: flex;
            justify-content: center;
            gap: 60px;
            margin-top: 40px;
            flex-wrap: wrap;
        }
        
        .hero-stat {
            text-align: center;
            background: rgba(255,255,255,0.15);
            padding: 20px 30px;
            border-radius: 16px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.2);
            min-width: 120px;
        }
        
        .hero-stat-value {
            font-size: 2.8rem;
            font-weight: 700;
            color: white;
            line-height: 1.1;
        }
        
        .hero-stat-label {
            font-size: 0.85rem;
            color: rgba(255,255,255,0.85);
            text-transform: uppercase;
            letter-spacing: 1.5px;
            margin-top: 8px;
        }
        
        /* Section titles */
        .section-title {
            font-size: 1.8rem;
            font-weight: 700;
            color: #006666;
            text-align: center;
            margin-bottom: 10px;
        }
        
        .section-subtitle {
            font-size: 1rem;
            color: #64748b;
            text-align: center;
            margin-bottom: 40px;
        }
        
        /* Feature cards */
        .feature-card {
            background: #ffffff;
            border-radius: 20px;
            padding: 35px 25px;
            text-align: center;
            box-shadow: 0 8px 30px rgba(0, 102, 102, 0.08);
            transition: all 0.4s ease;
            height: 100%;
            border: 1px solid #e0f7f7;
            position: relative;
            overflow: hidden;
        }
        
        .feature-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #00a99d, #006666);
            opacity: 0;
            transition: opacity 0.3s ease;
        }
        
        .feature-card:hover {
            transform: translateY(-8px);
            box-shadow: 0 20px 50px rgba(0, 102, 102, 0.15);
            border-color: #00a99d;
        }
        
        .feature-card:hover::before {
            opacity: 1;
        }
        
        .feature-icon-wrapper {
            width: 70px;
            height: 70px;
            background: linear-gradient(135deg, #e0f7f7 0%, #f0fffe 100%);
            border-radius: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 20px;
            border: 2px solid #00a99d;
        }
        
        .feature-icon {
            font-size: 2rem;
        }
        
        .feature-title {
            font-size: 1.15rem;
            font-weight: 600;
            color: #006666;
            margin-bottom: 12px;
        }
        
        .feature-desc {
            font-size: 0.9rem;
            color: #64748b;
            line-height: 1.7;
        }
        
        /* Domain badges */
        .domains-container {
            background: #ffffff;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 8px 30px rgba(0, 102, 102, 0.08);
            border: 1px solid #e0f7f7;
            text-align: center;
        }
        
        .domain-badge {
            display: inline-block;
            padding: 10px 20px;
            margin: 6px;
            border-radius: 25px;
            font-size: 0.9rem;
            font-weight: 500;
            color: white;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        }
        
        .domain-badge:hover {
            transform: translateY(-3px);
            box-shadow: 0 6px 20px rgba(0,0,0,0.2);
        }
        
        /* CTA section */
        .cta-container {
            text-align: center;
            padding: 50px 40px;
            background: linear-gradient(135deg, #f8fafc 0%, #e0f7f7 100%);
            border-radius: 24px;
            margin-top: 50px;
            border: 2px solid #00a99d;
        }
        
        .cta-title {
            font-size: 1.8rem;
            font-weight: 700;
            color: #006666;
            margin-bottom: 15px;
        }
        
        .cta-subtitle {
            font-size: 1.05rem;
            color: #64748b;
            margin-bottom: 30px;
        }
        
        /* How it works steps */
        .steps-container {
            display: flex;
            justify-content: center;
            gap: 30px;
            flex-wrap: wrap;
            margin: 40px 0;
        }
        
        .step-item {
            background: #ffffff;
            border-radius: 16px;
            padding: 25px;
            text-align: center;
            width: 200px;
            box-shadow: 0 6px 25px rgba(0, 102, 102, 0.08);
            border: 1px solid #e0f7f7;
            position: relative;
        }
        
        .step-number {
            width: 40px;
            height: 40px;
            background: linear-gradient(135deg, #00a99d, #006666);
            color: white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2rem;
            font-weight: 700;
            margin: 0 auto 15px;
        }
        
        .step-title {
            font-size: 1rem;
            font-weight: 600;
            color: #006666;
            margin-bottom: 8px;
        }
        
        .step-desc {
            font-size: 0.85rem;
            color: #64748b;
        }
        
        /* Back button styling */
        .back-btn-container .stButton > button {
            background: #ffffff;
            color: #006666;
            border: 2px solid #00a99d;
            padding: 8px 20px;
            font-weight: 600;
        }
        
        .back-btn-container .stButton > button:hover {
            background: #e0f7f7;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Back button to AI Hub
    st.markdown('<div class="back-btn-container">', unsafe_allow_html=True)
    if st.button("🏠 ← Back to AI Hub", key="back_to_hub_landing"):
        st.session_state.current_page = "home"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Hero Section
    st.markdown("""
    <div class="hero-container">
        <span class="hero-badge">✨ AI-Powered Career Matching</span>
        <h1 class="hero-title">CareerMatch AI</h1>
        <p class="hero-subtitle">
            Getting you to your dream career. Upload your resume and discover 
            personalized job recommendations powered by advanced AI analysis 
            of your skills, experience, and education.
        </p>
        <div class="hero-stats">
            <div class="hero-stat">
                <div class="hero-stat-value">95+</div>
                <div class="hero-stat-label">Job Roles</div>
            </div>
            <div class="hero-stat">
                <div class="hero-stat-value">12</div>
                <div class="hero-stat-label">Domains</div>
            </div>
            <div class="hero-stat">
                <div class="hero-stat-value">AI</div>
                <div class="hero-stat-label">Powered</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # How It Works Section
    st.markdown('<h2 class="section-title">How It Works</h2>', unsafe_allow_html=True)
    st.markdown('<p class="section-subtitle">Three simple steps to your perfect career match</p>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="steps-container">
        <div class="step-item">
            <div class="step-number">1</div>
            <div class="step-title">Upload Resume</div>
            <div class="step-desc">PDF, DOCX, TXT, or even images</div>
        </div>
        <div class="step-item">
            <div class="step-number">2</div>
            <div class="step-title">AI Analysis</div>
            <div class="step-desc">Skills & experience extraction</div>
        </div>
        <div class="step-item">
            <div class="step-number">3</div>
            <div class="step-title">Get Matches</div>
            <div class="step-desc">Personalized job recommendations</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("")
    
    # Features Section
    st.markdown('<h2 class="section-title">Key Features</h2>', unsafe_allow_html=True)
    st.markdown('<p class="section-subtitle">Why professionals trust our recommendation engine</p>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon-wrapper">
                <span class="feature-icon">📄</span>
            </div>
            <div class="feature-title">Multi-Format Support</div>
            <div class="feature-desc">Upload PDF, DOCX, TXT files or images. Our OCR technology handles scanned documents.</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon-wrapper">
                <span class="feature-icon">🧠</span>
            </div>
            <div class="feature-title">AI-Powered Analysis</div>
            <div class="feature-desc">Advanced NLP extracts skills, experience, and education with semantic matching.</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon-wrapper">
                <span class="feature-icon">🎯</span>
            </div>
            <div class="feature-title">Domain Detection</div>
            <div class="feature-desc">Automatically detects your field - IT, Finance, Medical, Engineering & more.</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon-wrapper">
                <span class="feature-icon">📊</span>
            </div>
            <div class="feature-title">Skill Gap Analysis</div>
            <div class="feature-desc">See matched & missing skills with personalized upskilling recommendations.</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("")
    st.markdown("")
    
    # Supported Domains
    st.markdown('<h2 class="section-title">Supported Domains</h2>', unsafe_allow_html=True)
    st.markdown('<p class="section-subtitle">Comprehensive coverage across all major industries</p>', unsafe_allow_html=True)
    
    domains = [
        ("IT", "#00a99d"), ("Finance", "#006666"), ("HR", "#008b8b"),
        ("Marketing", "#00c9b7"), ("Sales", "#004d4d"), ("Design", "#20b2aa"),
        ("Medical", "#00a99d"), ("Arts", "#006666"), ("Engineering", "#008b8b"),
        ("Operations", "#00c9b7"), ("Administration", "#004d4d"), ("Support", "#20b2aa")
    ]
    
    st.markdown('<div class="domains-container">', unsafe_allow_html=True)
    domain_html = " ".join([f'<span class="domain-badge" style="background: {color};">{name}</span>' for name, color in domains])
    st.markdown(f'{domain_html}', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("")
    
    # CTA Section
    st.markdown("""
    <div class="cta-container">
        <h2 class="cta-title">Ready to Find Your Perfect Match?</h2>
        <p class="cta-subtitle">Upload your resume now and get instant AI-powered job recommendations</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Upload Your Resume Now", type="primary", use_container_width=True):
            st.session_state.resume_page = "upload"
            st.rerun()


def render_upload_page():
    """Render the main upload and analysis interface - Teal Professional Theme."""
    
    render_custom_css()
    
    # Additional upload page specific CSS
    st.markdown("""
    <style>
        /* Upload page specific styles */
        .upload-header-container {
            background: linear-gradient(135deg, #ffffff 0%, #e0f7f7 100%);
            padding: 30px 40px;
            border-radius: 20px;
            margin-bottom: 30px;
            border: 1px solid #00a99d;
            position: relative;
            overflow: hidden;
        }
        
        .upload-header-container::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 5px;
            background: linear-gradient(90deg, #00a99d, #006666, #00a99d);
        }
        
        .page-title {
            font-size: 2.2rem;
            font-weight: 700;
            color: #006666;
            margin: 0 0 10px 0;
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .page-title-icon {
            width: 50px;
            height: 50px;
            background: linear-gradient(135deg, #00a99d, #006666);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
        }
        
        .page-subtitle {
            color: #64748b;
            font-size: 1.05rem;
            margin: 0;
            line-height: 1.6;
        }
        
        /* Upload section card */
        .upload-section {
            background: #ffffff;
            border-radius: 16px;
            padding: 25px;
            box-shadow: 0 4px 20px rgba(0, 102, 102, 0.08);
            border: 1px solid #e0f7f7;
            margin-bottom: 20px;
        }
        
        .upload-section-title {
            font-size: 1.1rem;
            font-weight: 600;
            color: #006666;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
            padding-bottom: 12px;
            border-bottom: 2px solid #e0f7f7;
        }
        
        /* Results card */
        .results-card {
            background: #ffffff;
            border-radius: 16px;
            padding: 25px;
            box-shadow: 0 4px 20px rgba(0, 102, 102, 0.08);
            border: 1px solid #e0f7f7;
        }
        
        /* Navigation buttons */
        .nav-btn-row {
            display: flex;
            gap: 10px;
            margin-bottom: 25px;
        }
        
        .nav-btn {
            background: #ffffff;
            color: #006666;
            border: 2px solid #00a99d;
            padding: 10px 20px;
            border-radius: 10px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }
        
        .nav-btn:hover {
            background: #e0f7f7;
            border-color: #006666;
        }
        
        /* Domain info badge */
        .domain-info {
            background: linear-gradient(135deg, #e0f7f7 0%, #f0fffe 100%);
            border: 1px solid #00a99d;
            border-radius: 12px;
            padding: 15px 20px;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .domain-info-icon {
            font-size: 1.5rem;
        }
        
        .domain-info-text {
            color: #006666;
            font-weight: 500;
        }
        
        /* Recommendations header */
        .reco-header {
            background: linear-gradient(135deg, #00a99d 0%, #006666 100%);
            color: white;
            padding: 20px 25px;
            border-radius: 16px 16px 0 0;
            margin: 30px 0 0 0;
        }
        
        .reco-header h2 {
            margin: 0;
            font-size: 1.4rem;
            font-weight: 600;
        }
        
        /* Resume preview text area - ensure visibility */
        [data-testid="stTextArea"] textarea {
            background-color: #f8fafc !important;
            color: #1e293b !important;
            border: 2px solid #e0f7f7 !important;
            border-radius: 10px !important;
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace !important;
            font-size: 0.9rem !important;
            line-height: 1.6 !important;
            padding: 15px !important;
        }
        
        [data-testid="stTextArea"] textarea:disabled {
            background-color: #f0fffe !important;
            color: #1e293b !important;
            opacity: 1 !important;
            -webkit-text-fill-color: #1e293b !important;
        }
        
        /* Preview container styling */
        .resume-preview-container {
            background: #ffffff;
            border-radius: 12px;
            padding: 5px;
            border: 1px solid #e0f7f7;
            margin-bottom: 15px;
        }
        
        /* Code block styling for resume preview */
        [data-testid="stCode"] {
            background: #f8fafc !important;
            border-radius: 10px !important;
            border: 1px solid #e0f7f7 !important;
        }
        
        [data-testid="stCode"] pre {
            background: #f8fafc !important;
            color: #1e293b !important;
            padding: 15px !important;
            border-radius: 10px !important;
            font-size: 0.85rem !important;
            line-height: 1.7 !important;
            white-space: pre-wrap !important;
            word-wrap: break-word !important;
            max-height: 250px !important;
            overflow-y: auto !important;
        }
        
        [data-testid="stCode"] code {
            color: #1e293b !important;
            background: transparent !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Back buttons - to intro and to AI Hub
    col_hub, col_back, col_spacer = st.columns([1, 1, 10])
    with col_hub:
        if st.button("🏠 Hub", help="Back to AI Model Hub"):
            st.session_state.current_page = "home"
            st.rerun()
    with col_back:
        if st.button("← Intro", help="Back to Resume Recommender intro"):
            st.session_state.resume_page = "landing"
            st.rerun()
    
    # Page header
    st.markdown("""
    <div class="upload-header-container">
        <h1 class="page-title">
            <span class="page-title-icon">📄</span>
            CareerMatch AI
        </h1>
        <p class="page-subtitle">Upload your resume to get AI-powered job recommendations based on your skills and experience.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if "resume_text" not in st.session_state:
        st.session_state.resume_text = ""
    if "jobs" not in st.session_state:
        st.session_state.jobs = load_job_taxonomy()
    if "analysis_done" not in st.session_state:
        st.session_state.analysis_done = False
    
    # Sidebar for taxonomy management
    with st.sidebar:
        st.markdown("### ⚙️ Job Taxonomy Settings")
        
        # Upload custom taxonomy
        uploaded_taxonomy = st.file_uploader("Upload Custom Taxonomy (JSON)", type=["json"], key="taxonomy_upload")
        if uploaded_taxonomy:
            try:
                custom_jobs = json.load(uploaded_taxonomy)
                st.session_state.jobs = custom_jobs
                st.success(f"Loaded {len(custom_jobs)} jobs from custom taxonomy!")
            except json.JSONDecodeError:
                st.error("Invalid JSON file. Please check the format.")
        
        # Load default taxonomy button
        if st.button("🔄 Load Default Taxonomy"):
            st.session_state.jobs = load_job_taxonomy()
            st.success("Default taxonomy loaded!")
        
        # Show current taxonomy summary
        st.markdown(f"**Current Jobs:** {len(st.session_state.jobs)}")
        
        # Expandable taxonomy editor
        with st.expander("📝 Edit Taxonomy (JSON)"):
            taxonomy_json = st.text_area(
                "Taxonomy JSON",
                value=json.dumps(st.session_state.jobs, indent=2),
                height=300,
                label_visibility="collapsed"
            )
            if st.button("💾 Save Taxonomy Changes"):
                try:
                    st.session_state.jobs = json.loads(taxonomy_json)
                    st.success("Taxonomy updated!")
                except json.JSONDecodeError:
                    st.error("Invalid JSON. Please fix and try again.")
        
        st.markdown("---")
        st.markdown("### 🔧 Model Settings")
        
        # Model selector (optional advanced feature)
        model_option = st.selectbox(
            "Sentence Transformer Model",
            ["all-MiniLM-L6-v2", "all-mpnet-base-v2 (larger, slower)"],
            index=0
        )
        if "mpnet" in model_option:
            st.warning("⚠️ Larger model requires more memory and time to load.")
        
        st.markdown("---")
        
        # Home button
        if st.button("🏠 Back to AI Hub", use_container_width=True):
            st.session_state.current_page = "home"
            st.rerun()
    
    # Main content area
    left_col, right_col = st.columns([1, 2])
    
    with left_col:
        st.markdown('<p class="section-header">📤 Upload Resume</p>', unsafe_allow_html=True)
        
        # File uploader - supports documents and images (OCR)
        uploaded_file = st.file_uploader(
            "Upload PDF, DOCX, TXT, or Image (PNG/JPG)",
            type=["pdf", "docx", "txt", "png", "jpg", "jpeg", "tiff", "tif", "bmp", "webp"],
            key="resume_upload"
        )
        
        # Show OCR status
        if not is_ocr_available():
            st.caption("💡 Install pytesseract for image/scanned PDF support")
        
        st.markdown("**Or paste your resume text:**")
        pasted_text = st.text_area("Resume Text", height=200, placeholder="Paste your resume content here...", label_visibility="collapsed")
        
        # Action buttons
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            analyze_btn = st.button("🚀 Analyze Resume", type="primary", use_container_width=True)
        
        with col_btn2:
            sample_btn = st.button("📋 Run Sample", use_container_width=True)
        
        # Handle sample button
        if sample_btn:
            try:
                with open(SAMPLE_RESUME_PATH, 'r') as f:
                    st.session_state.resume_text = f.read()
                st.session_state.analysis_done = True
                st.rerun()
            except FileNotFoundError:
                st.error(f"Sample resume not found at {SAMPLE_RESUME_PATH}")
        
        # Handle analyze button
        if analyze_btn:
            if uploaded_file:
                text, error = parse_resume(uploaded_file)
                if error:
                    st.error(error)
                else:
                    st.session_state.resume_text = text
                    st.session_state.analysis_done = True
            elif pasted_text.strip():
                st.session_state.resume_text = pasted_text.strip()
                st.session_state.analysis_done = True
            else:
                st.warning("Please upload a file or paste resume text.")
    
    # Right column: Results
    with right_col:
        resume_text = st.session_state.resume_text
        
        if resume_text:
            # Validation checks
            if len(resume_text) < MIN_RESUME_LENGTH:
                st.markdown('<div class="warning-box">⚠️ Resume too short—please provide more detail or paste full text.</div>', unsafe_allow_html=True)
            
            if not detect_language(resume_text):
                st.markdown('<div class="warning-box">⚠️ Non-English content detected—model expects English text for best results.</div>', unsafe_allow_html=True)
            
            # Preview section
            st.markdown('<p class="section-header">📄 Resume Preview</p>', unsafe_allow_html=True)
            preview_text = resume_text[:MAX_PREVIEW_LENGTH]
            if len(resume_text) > MAX_PREVIEW_LENGTH:
                preview_text += "..."
            
            # Get all skills for highlighting
            all_skills = get_all_skills_from_taxonomy(st.session_state.jobs)
            extracted_skills = extract_skills(resume_text, all_skills)
            
            # Display preview safely - using code block for better visibility
            clean_preview = clean_text(preview_text)
            st.markdown('<div class="resume-preview-container">', unsafe_allow_html=True)
            st.code(clean_preview, language=None)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Quick Profile
            st.markdown('<p class="section-header">👤 Quick Profile</p>', unsafe_allow_html=True)
            
            degree = extract_degree(resume_text)
            years = extract_years_experience(resume_text)
            projects = extract_projects(resume_text)
            
            prof_col1, prof_col2, prof_col3 = st.columns(3)
            
            with prof_col1:
                st.markdown(f"""
                <div class="profile-card">
                    <div class="profile-stat">
                        <div class="profile-stat-value">{degree or 'N/A'}</div>
                        <div class="profile-stat-label">Education</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with prof_col2:
                st.markdown(f"""
                <div class="profile-card">
                    <div class="profile-stat">
                        <div class="profile-stat-value">{years or 'N/A'}</div>
                        <div class="profile-stat-label">Years Experience</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with prof_col3:
                st.markdown(f"""
                <div class="profile-card">
                    <div class="profile-stat">
                        <div class="profile-stat-value">{len(extracted_skills)}</div>
                        <div class="profile-stat-label">Skills Detected</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            # Skills section
            st.markdown('<p class="section-header">🛠️ Detected Skills</p>', unsafe_allow_html=True)
            if extracted_skills:
                st.markdown(render_skill_pills(extracted_skills), unsafe_allow_html=True)
            else:
                st.info("No skills detected from the taxonomy. Try expanding your resume or updating the job taxonomy.")
            
            # Projects section
            st.markdown('<p class="section-header">💼 Projects</p>', unsafe_allow_html=True)
            if projects:
                for project in projects:
                    st.markdown(f'<div class="project-snippet">{escape_html(project)}</div>', unsafe_allow_html=True)
            else:
                st.info("No project descriptions detected.")
            
            st.markdown("---")
            
            # ATS Compatibility Analysis (NEW FEATURE)
            st.markdown('<p class="section-header">🎯 ATS Compatibility</p>', unsafe_allow_html=True)
            ats_result = calculate_ats_score(resume_text, extracted_skills)
            display_ats_score_card(ats_result)
            
            st.markdown("")
            
            # Salary Estimation (NEW FEATURE)
            st.markdown('<p class="section-header">💰 Estimated Salary Range</p>', unsafe_allow_html=True)
            # Detect domain from recommendations if available
            domain = None
            if st.session_state.analysis_done and "temp_recommendations" in st.session_state:
                recs = st.session_state.temp_recommendations
                if recs and len(recs) > 0:
                    domain = recs[0].get("detected_domains", [None])[0]
            
            salary_data = estimate_salary_range(extracted_skills, years, domain)
            display_salary_card(salary_data)
    
    # Job Recommendations Section (Full Width)
    if st.session_state.resume_text and st.session_state.analysis_done:
        st.markdown("---")
        
        with st.spinner("Analyzing resume and finding best job matches..."):
            recommendations = recommend_jobs(
                st.session_state.resume_text,
                st.session_state.jobs
            )
            # Store for salary estimation
            st.session_state.temp_recommendations = recommendations
        
        if recommendations:
            # Get extracted skills for analytics
            all_skills = get_all_skills_from_taxonomy(st.session_state.jobs)
            extracted_skills = extract_skills(st.session_state.resume_text, all_skills)
            degree = extract_degree(st.session_state.resume_text)
            years = extract_years_experience(st.session_state.resume_text)
            projects = extract_projects(st.session_state.resume_text)
            
            # Get detected domain
            detected_domains = recommendations[0].get("detected_domains", ["General"])
            domain_str = ", ".join(detected_domains)
            domain = detected_domains[0] if detected_domains else None
            
            # Calculate ATS score and salary for analytics
            ats_result = calculate_ats_score(st.session_state.resume_text, extracted_skills)
            salary_data = estimate_salary_range(extracted_skills, years, domain)
            
            # Calculate profile strength
            profile_strength = calculate_profile_strength(
                st.session_state.resume_text,
                extracted_skills,
                years,
                ats_result["score"],
                degree
            )
            
            # Display Analytics Dashboard (NEW FEATURE)
            st.markdown('<div class="analytics-dashboard">', unsafe_allow_html=True)
            display_analytics_dashboard(
                profile_strength,
                ats_result,
                salary_data,
                recommendations,
                extracted_skills,
                domain
            )
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown("---")
            st.markdown('<p class="section-header">🎯 Recommended Jobs</p>', unsafe_allow_html=True)
            st.markdown("---")
            st.markdown('<p class="section-header">🎯 Recommended Jobs</p>', unsafe_allow_html=True)
        
        if recommendations:
            # Show detected domain(s)
            detected_domains = recommendations[0].get("detected_domains", ["General"])
            domain_str = ", ".join(detected_domains)
            st.info(f"📊 **Detected Resume Domain(s):** {domain_str}")
            
            # Check if all scores are very low (below 30%)
            top_score = recommendations[0]["score"] if recommendations else 0
            if top_score < 0.30:
                st.warning("""
                ⚠️ **Low Match Scores Detected**
                
                Your resume doesn't closely match the available job roles in the taxonomy. This could mean:
                - Your skills/experience are in a different domain than the available jobs
                - Consider uploading a custom job taxonomy that matches your field
                - The taxonomy may need more diverse job roles
                
                *Showing best available matches below:*
                """)
            
            # Upskilling suggestions
            upskill_suggestions = get_upskilling_suggestions(recommendations)
            if upskill_suggestions and top_score >= 0.25:  # Only show upskilling if somewhat relevant
                st.markdown("### 📈 Top Upskilling Suggestions")
                st.markdown("*Based on the most common missing skills across your top job matches:*")
                for skill in upskill_suggestions:
                    st.markdown(f'<div class="upskill-item">📚 Learn <strong>{escape_html(skill)}</strong></div>', unsafe_allow_html=True)
                st.markdown("")
            
            # Job cards
            for i, job in enumerate(recommendations):
                render_job_card(job, show_explanation=True, resume_text=st.session_state.resume_text)
                if i < len(recommendations) - 1:
                    st.markdown("")
            
            # Download report button
            st.markdown("---")
            report = generate_report(
                st.session_state.resume_text,
                extract_degree(st.session_state.resume_text),
                extract_years_experience(st.session_state.resume_text),
                extracted_skills,
                projects,
                recommendations
            )
            
            report_json = json.dumps(report, indent=2)
            st.download_button(
                label="📥 Download JSON Report",
                data=report_json,
                file_name="resume_analysis_report.json",
                mime="application/json",
                use_container_width=True
            )
        else:
            st.warning("No job recommendations available. Please check the job taxonomy or try a different resume.")
    
    elif not st.session_state.resume_text:
        st.info("👆 Upload a resume or paste text to get started. Click 'Run Sample' to try with a demo resume.")


def display_ats_score_card(ats_result: dict):
    """Display ATS compatibility score card."""
    score = ats_result["score"]
    rating = ats_result["rating"]
    color = ats_result["color"]
    
    st.markdown(f"""
    <div class="ats-score-container">
        <div class="ats-score-circle" style="border-color: {color}; color: {color};">
            {score}
        </div>
        <div class="ats-score-text">ATS Compatibility Score</div>
        <div class="ats-score-rating" style="color: {color};">{rating}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Show recommendations
    if ats_result["recommendations"]:
        st.markdown("**Recommendations:**")
        for rec in ats_result["recommendations"]:
            priority_class = ""
            if rec["priority"] == "High":
                priority_class = "ats-recommendation-high"
            elif rec["priority"] == "Medium":
                priority_class = "ats-recommendation-medium"
            
            st.markdown(f"""
            <div class="ats-recommendation-item {priority_class}">
                {rec['icon']} {rec['text']}
            </div>
            """, unsafe_allow_html=True)
    
    # Show breakdown in expander
    with st.expander("📊 View Detailed Breakdown"):
        breakdown = ats_result["breakdown"]
        for category, data in breakdown.items():
            category_name = category.replace("_", " ").title()
            max_score = data.get("max_score", data.get("max", 1))  # Handle both key names
            score_pct = int((data["score"] / max_score) * 100) if max_score > 0 else 0
            st.markdown(f"""
            <div class="ats-breakdown-item">
                <span class="ats-breakdown-label">{category_name}</span>
                <span class="ats-breakdown-score">{data['score']}/{max_score} ({score_pct}%)</span>
            </div>
            """, unsafe_allow_html=True)


def display_salary_card(salary_data: dict):
    """Display salary estimation card."""
    min_sal = salary_data["min"]
    median_sal = salary_data["median"]
    max_sal = salary_data["max"]
    confidence = salary_data["confidence"]
    
    confidence_class = f"salary-confidence-{confidence}"
    
    st.markdown(f"""
    <div class="salary-card">
        <div class="salary-label">Estimated Salary Range</div>
        <div class="salary-range">
            ${min_sal:,} - ${max_sal:,}
        </div>
        <div class="salary-median">
            Median: ${median_sal:,} USD/year
        </div>
        <span class="salary-confidence {confidence_class}">
            {confidence.upper()} CONFIDENCE
        </span>
    </div>
    """, unsafe_allow_html=True)
    
    # Contributing factors
    if salary_data["factors"]:
        st.markdown("**Contributing Factors:**")
        factors_html = "".join([
            f'<span class="salary-factor-badge">{factor}</span>'
            for factor in salary_data["factors"]
        ])
        st.markdown(f'<div class="salary-factors">{factors_html}</div>', unsafe_allow_html=True)
    
    # Insights
    insights = get_salary_insights(salary_data, None)
    if insights:
        st.markdown('<div class="salary-insights">', unsafe_allow_html=True)
        for insight in insights:
            st.markdown(f'<div class="salary-insight-item">{insight}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


def display_analytics_dashboard(
    profile_data: dict,
    ats_result: dict,
    salary_data: dict,
    recommendations: list,
    extracted_skills: list,
    domain: str
):
    """Display comprehensive analytics dashboard."""
    st.markdown("""
    <div class="analytics-header">
        <h2 class="analytics-title">📊 Career Analytics Dashboard</h2>
        <p class="analytics-subtitle">Comprehensive analysis of your career profile</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Key Metrics Row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">💪</div>
            <div class="metric-value">{profile_data['percentage']}%</div>
            <div class="metric-label">Profile Strength</div>
            <div class="metric-sublabel">{profile_data['rating']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">🎯</div>
            <div class="metric-value">{ats_result['score']}</div>
            <div class="metric-label">ATS Score</div>
            <div class="metric-sublabel">{ats_result['rating']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        median_k = salary_data['median'] // 1000
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">💰</div>
            <div class="metric-value">${median_k}K</div>
            <div class="metric-label">Est. Salary</div>
            <div class="metric-sublabel">Median Annual</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Market insights
    market_insights = get_market_insights(domain, extracted_skills)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">📈</div>
            <div class="metric-value" style="color: {market_insights['color']}; font-size: 1.5rem;">
                {market_insights['demand_level']}
            </div>
            <div class="metric-label">Market Demand</div>
            <div class="metric-sublabel">{len(extracted_skills)} Skills</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("")
    
    # Skill Gap Analysis
    skill_gaps = analyze_skill_gaps(extracted_skills, recommendations)
    
    if skill_gaps["critical_gaps"] or skill_gaps["important_gaps"]:
        st.markdown('<div class="skill-gap-section">', unsafe_allow_html=True)
        st.markdown('<h3 class="skill-gap-header">🎓 Top Skills to Learn</h3>', unsafe_allow_html=True)
        
        # Show critical gaps
        for gap in skill_gaps["critical_gaps"][:3]:
            st.markdown(f"""
            <div class="skill-gap-item">
                <span class="skill-gap-name">{escape_html(gap['skill'])}</span>
                <span class="skill-gap-priority priority-high">{gap['priority']} Priority</span>
            </div>
            """, unsafe_allow_html=True)
        
        # Show important gaps
        for gap in skill_gaps["important_gaps"][:2]:
            st.markdown(f"""
            <div class="skill-gap-item">
                <span class="skill-gap-name">{escape_html(gap['skill'])}</span>
                <span class="skill-gap-priority priority-medium">{gap['priority']} Priority</span>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("")
    
    # Improvement Roadmap
    roadmap = generate_improvement_roadmap(profile_data, skill_gaps, market_insights)
    
    if roadmap:
        st.markdown("### 🗺️ Career Improvement Roadmap")
        st.markdown("*Prioritized action plan for career growth*")
        
        st.markdown('<div class="roadmap-container">', unsafe_allow_html=True)
        for item in roadmap:
            item_class = ""
            if item["impact"] == "High":
                item_class = "roadmap-item-high"
            elif item["impact"] == "Medium":
                item_class = "roadmap-item-medium"
            
            st.markdown(f"""
            <div class="roadmap-item {item_class}">
                <div class="roadmap-timeline">📅 {item['timeline']}</div>
                <div class="roadmap-action">{item['action']}</div>
                <div class="roadmap-details">{item['details']}</div>
                <div class="roadmap-badges">
                    <span class="roadmap-badge roadmap-badge-impact">Impact: {item['impact']}</span>
                    <span class="roadmap-badge roadmap-badge-effort">Effort: {item['effort']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("")
    
    # Market Insights Card
    if market_insights["trending_skills"]:
        st.markdown("""
        <div class="market-insight-card">
            <h3 style="color: #006666; margin-top: 0;">🔥 Trending Skills in Your Field</h3>
        </div>
        """, unsafe_allow_html=True)
        
        for skill in market_insights["trending_skills"][:3]:
            st.markdown(f"""
            <div class="trending-skill-item">
                <div class="trending-skill-name">{skill['skill']}</div>
                <div class="trending-skill-reason">{skill['reason']}</div>
            </div>
            """, unsafe_allow_html=True)


def render():
    """Main render function for the Resume Recommender page."""
    
    # Initialize page state
    if "resume_page" not in st.session_state:
        st.session_state.resume_page = "landing"
    
    # Page routing within resume recommender
    if st.session_state.resume_page == "landing":
        render_landing_page()
    elif st.session_state.resume_page == "upload":
        render_upload_page()
    else:
        st.session_state.resume_page = "landing"
        render_landing_page()

