"""
Smart Resume Recommender Page.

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

# Configuration
SAMPLE_RESUME_PATH = "utils/sample_resumes/resume_sample_1.txt"
MIN_RESUME_LENGTH = 50
MAX_PREVIEW_LENGTH = 2000


def render_skill_pills(skills: list[str], pill_class: str = "skill-pill") -> str:
    """Generate HTML for skill pills."""
    pills = "".join([f'<span class="{pill_class}">{escape_html(skill)}</span>' for skill in skills])
    return f'<div style="margin: 10px 0;">{pills}</div>'


def render_job_card(job: dict, show_explanation: bool = False, resume_text: str = "") -> None:
    """Render a job recommendation card."""
    score_pct = int(job["score"] * 100)
    title = escape_html(job['title'])
    description = escape_html(job['description'])
    domain = escape_html(job.get('domain', 'General'))
    
    # Domain badge color based on category
    domain_colors = {
        "IT": "#6366f1", "Finance": "#10b981", "HR": "#f59e0b",
        "Marketing": "#ec4899", "Sales": "#ef4444", "Design": "#8b5cf6",
        "Operations": "#06b6d4", "Administration": "#64748b",
        "Support": "#14b8a6", "Business": "#3b82f6",
        "Medical": "#dc2626", "Arts": "#a855f7", "Engineering": "#f97316"
    }
    domain_color = domain_colors.get(domain, "#6b7280")
    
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
    """Render the landing/intro page for resume recommender."""
    
    # Back button to AI Hub
    if st.button("🏠 ← Back to AI Hub", key="back_to_hub_landing"):
        st.session_state.current_page = "home"
        st.rerun()
    
    # Custom CSS for landing page
    st.markdown("""
    <style>
        /* Hero section */
        .hero-container {
            text-align: center;
            padding: 60px 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
            border-radius: 20px;
            margin-bottom: 40px;
            box-shadow: 0 20px 60px rgba(102, 126, 234, 0.4);
        }
        
        .hero-title {
            font-size: 3.5rem;
            font-weight: 800;
            color: white;
            margin-bottom: 15px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        
        .hero-subtitle {
            font-size: 1.4rem;
            color: rgba(255,255,255,0.95);
            margin-bottom: 30px;
            max-width: 700px;
            margin-left: auto;
            margin-right: auto;
            line-height: 1.6;
        }
        
        .hero-stats {
            display: flex;
            justify-content: center;
            gap: 50px;
            margin-top: 30px;
        }
        
        .hero-stat {
            text-align: center;
        }
        
        .hero-stat-value {
            font-size: 2.5rem;
            font-weight: 700;
            color: white;
        }
        
        .hero-stat-label {
            font-size: 0.9rem;
            color: rgba(255,255,255,0.8);
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        /* Feature cards */
        .feature-card {
            background: white;
            border-radius: 16px;
            padding: 30px;
            text-align: center;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
            height: 100%;
            border: 1px solid #f0f0f0;
        }
        
        .feature-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 20px 60px rgba(0,0,0,0.15);
        }
        
        .feature-icon {
            font-size: 3rem;
            margin-bottom: 15px;
        }
        
        .feature-title {
            font-size: 1.3rem;
            font-weight: 600;
            color: #2d3748;
            margin-bottom: 10px;
        }
        
        .feature-desc {
            font-size: 0.95rem;
            color: #6b7280;
            line-height: 1.6;
        }
        
        /* Domain badges */
        .domain-badge {
            display: inline-block;
            padding: 8px 16px;
            margin: 5px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 500;
            color: white;
        }
        
        /* CTA container */
        .cta-container {
            text-align: center;
            padding: 40px;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Hero Section
    st.markdown("""
    <div class="hero-container">
        <h1 class="hero-title">🎯 Smart Resume Recommender</h1>
        <p class="hero-subtitle">
            Upload your resume and get AI-powered job recommendations instantly. 
            Our intelligent system analyzes your skills, experience, and education 
            to match you with the perfect career opportunities.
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
    
    # Features Section
    st.markdown("### ✨ Key Features")
    st.markdown("")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📄</div>
            <div class="feature-title">Multi-Format Support</div>
            <div class="feature-desc">Upload PDF, DOCX, TXT files or even images. Our OCR technology handles scanned documents too.</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🧠</div>
            <div class="feature-title">AI-Powered Analysis</div>
            <div class="feature-desc">Advanced NLP extracts skills, experience, and education. Semantic matching finds the best job fits.</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🎯</div>
            <div class="feature-title">Domain Detection</div>
            <div class="feature-desc">Automatically detects your field - IT, Finance, Medical, Engineering, Arts & more.</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📊</div>
            <div class="feature-title">Skill Gap Analysis</div>
            <div class="feature-desc">See matched skills, missing skills, and get personalized upskilling recommendations.</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("")
    st.markdown("")
    
    # Supported Domains
    st.markdown("### 🌐 Supported Domains")
    st.markdown("")
    
    domains = [
        ("IT", "#6366f1"), ("Finance", "#10b981"), ("HR", "#f59e0b"),
        ("Marketing", "#ec4899"), ("Sales", "#ef4444"), ("Design", "#8b5cf6"),
        ("Medical", "#dc2626"), ("Arts", "#a855f7"), ("Engineering", "#f97316"),
        ("Operations", "#06b6d4"), ("Administration", "#64748b"), ("Support", "#14b8a6")
    ]
    
    domain_html = " ".join([f'<span class="domain-badge" style="background: {color};">{name}</span>' for name, color in domains])
    st.markdown(f'<div style="text-align: center;">{domain_html}</div>', unsafe_allow_html=True)
    
    st.markdown("")
    st.markdown("")
    
    # CTA Button
    st.markdown('<div class="cta-container">', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Upload Your Resume Now", type="primary", use_container_width=True):
            st.session_state.resume_page = "upload"
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_upload_page():
    """Render the main upload and analysis interface."""
    
    render_custom_css()
    
    # Back buttons - to intro and to AI Hub
    col_hub, col_back, col_title = st.columns([1, 1, 10])
    with col_hub:
        if st.button("🏠 Hub", help="Back to AI Model Hub"):
            st.session_state.current_page = "home"
            st.rerun()
    with col_back:
        if st.button("← Intro", help="Back to Resume Recommender intro"):
            st.session_state.resume_page = "landing"
            st.rerun()
    
    with col_title:
        st.markdown('<h1 class="main-header">📄 Smart Resume Recommender</h1>', unsafe_allow_html=True)
    
    st.markdown('<p class="sub-header">Upload your resume to get AI-powered job recommendations based on your skills and experience.</p>', unsafe_allow_html=True)
    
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
            
            # Display preview safely using st.text_area (avoids HTML rendering issues)
            # Clean the text before display
            clean_preview = clean_text(preview_text)
            with st.container():
                st.text_area("Resume Content", clean_preview, height=200, disabled=True, label_visibility="collapsed")
            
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
    
    # Job Recommendations Section (Full Width)
    if st.session_state.resume_text and st.session_state.analysis_done:
        st.markdown("---")
        st.markdown('<p class="section-header">🎯 Recommended Jobs</p>', unsafe_allow_html=True)
        
        with st.spinner("Analyzing resume and finding best job matches..."):
            recommendations = recommend_jobs(
                st.session_state.resume_text,
                st.session_state.jobs
            )
        
        if recommendations:
            # Get extracted skills for report
            all_skills = get_all_skills_from_taxonomy(st.session_state.jobs)
            extracted_skills = extract_skills(st.session_state.resume_text, all_skills)
            projects = extract_projects(st.session_state.resume_text)
            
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

