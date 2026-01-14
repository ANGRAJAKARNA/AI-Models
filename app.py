"""
AI Model Hub - Main Application Entry Point.

A unified platform for multiple AI/ML models including:
- CareerMatch AI (Resume Recommender)
- Personal Meeting AI (Coming Soon)
- Healthcare AI (Coming Soon)
- Movie Recommender (Coming Soon)

Features:
- User authentication (login/register)
- Admin dashboard with user management
- Page visit analytics

Run:
    streamlit run app.py

Author: AI Model Hub Team
"""

import streamlit as st

from utils.common import render_hub_css
from utils.auth import track_page_visit
from pages import resume_recommender, personal_meeting, healthcare_ai, movie_recommender
from pages.auth import login, register, admin_dashboard


# ============================================================================
# Home Page
# ============================================================================

def render_home_page():
    """Render the AI Model Hub home page with futuristic HUD design."""
    
    # Track page visit
    if st.session_state.get('authenticated') and st.session_state.get('user'):
        track_page_visit(st.session_state.user.get('email', ''), 'AI Model Hub')
    
    render_hub_css()
    
    # User info in sidebar - Cyber style
    with st.sidebar:
        if st.session_state.get('authenticated') and st.session_state.get('user'):
            user = st.session_state.user
            st.markdown("""
            <div style="font-family: 'Courier New', monospace; color: #00ffff; padding: 10px 0;">
                <div style="font-size: 0.7rem; letter-spacing: 3px; opacity: 0.6;">OPERATOR</div>
                <div style="font-size: 1.1rem; margin: 5px 0; text-shadow: 0 0 10px #00ffff;">{}</div>
                <div style="font-size: 0.8rem; opacity: 0.7;">{}</div>
            </div>
            """.format(user.get('name', 'User').upper(), user.get('email', '')), unsafe_allow_html=True)
            
            st.markdown("---")
            
            if st.button("⏻ DISCONNECT", use_container_width=True):
                st.session_state.authenticated = False
                st.session_state.user = None
                st.session_state.is_admin = False
                st.session_state.current_page = "login"
                st.rerun()
    
    # HUD Hero Section
    st.markdown("""
    <div class="hud-hero">
        <h1 class="hub-title">◈ AI MODEL HUB ◈</h1>
        <p class="hub-subtitle">
            // NEURAL INTERFACE ACTIVE // ACCESS GRANTED TO AI SUBSYSTEMS //
            <br>EXPLORE INTELLIGENT MODELS FOR DATA TRANSFORMATION AND ANALYSIS
        </p>
        <div class="status-indicator">SYSTEM ONLINE</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Section Title
    st.markdown('<h2 class="section-title">AVAILABLE MODULES</h2>', unsafe_allow_html=True)
    
    # Model Cards Grid
    col1, col2 = st.columns(2)
    
    with col1:
        # Resume Recommender Card (Active)
        st.markdown("""
        <div class="model-card active">
            <div>
                <div class="model-icon">⬡</div>
                <div class="model-title">Resume Analyzer</div>
                <div class="model-desc">
                    Neural network powered career matching system. Analyzes 
                    skills, experience matrices, and educational parameters 
                    to compute optimal job recommendations across 12 domains.
                </div>
            </div>
            <span class="status-badge status-active">◉ ONLINE</span>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("► INITIALIZE MODULE", key="btn_resume", use_container_width=True):
            st.session_state.current_page = "resume"
            st.rerun()
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Healthcare AI Card (Coming Soon)
        st.markdown("""
        <div class="model-card coming-soon">
            <div>
                <div class="model-icon">✚</div>
                <div class="model-title">Medical Analysis</div>
                <div class="model-desc">
                    Deep learning diagnostic assistant. Medical imaging 
                    analysis, symptom pattern recognition, and clinical 
                    decision support protocols.
                </div>
            </div>
            <span class="status-badge status-coming-soon">◌ PENDING</span>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("◇ VIEW SPECS", key="btn_healthcare", use_container_width=True):
            st.session_state.current_page = "healthcare"
            st.rerun()
    
    with col2:
        # Personal Meeting AI Card (Coming Soon)
        st.markdown("""
        <div class="model-card coming-soon">
            <div>
                <div class="model-icon">◈</div>
                <div class="model-title">Meeting Assistant</div>
                <div class="model-desc">
                    AI-powered meeting coordination system. Smart scheduling, 
                    real-time transcription, action item extraction, and 
                    intelligent meeting summary generation.
                </div>
            </div>
            <span class="status-badge status-coming-soon">◌ PENDING</span>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("◇ VIEW SPECS", key="btn_personal_meeting", use_container_width=True):
            st.session_state.current_page = "personal_meeting"
            st.rerun()
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Movie Recommender Card (Coming Soon)
        st.markdown("""
        <div class="model-card coming-soon">
            <div>
                <div class="model-icon">▣</div>
                <div class="model-title">Entertainment AI</div>
                <div class="model-desc">
                    Collaborative filtering recommendation engine. 
                    Content-based neural matching for personalized 
                    media discovery and preference learning.
                </div>
            </div>
            <span class="status-badge status-coming-soon">◌ PENDING</span>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("◇ VIEW SPECS", key="btn_movie", use_container_width=True):
            st.session_state.current_page = "movie"
            st.rerun()
    
    # Stats Section - HUD Metrics Panel
    st.markdown("""
    <div class="stats-panel">
        <div class="stat-item">
            <div class="stat-value">04</div>
            <div class="stat-label">MODULES</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">95+</div>
            <div class="stat-label">JOB NODES</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">12</div>
            <div class="stat-label">DOMAINS</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">∞</div>
            <div class="stat-label">POTENTIAL</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Footer - Terminal style
    st.markdown("""
    <div class="hub-footer">
        <p>// <span class="highlight">AI MODEL HUB</span> v2.0 //</p>
        <p>POWERED BY NEURAL NETWORKS | SENTENCE TRANSFORMERS | DEEP LEARNING</p>
        <p style="margin-top: 10px; font-size: 0.7rem;">© 2024 SYSTEM INTERFACE</p>
    </div>
    """, unsafe_allow_html=True)


def render_resume_with_tracking():
    """Render resume recommender with page visit tracking."""
    if st.session_state.get('authenticated') and st.session_state.get('user'):
        track_page_visit(st.session_state.user.get('email', ''), 'Resume Recommender')
    resume_recommender.render()


def render_personal_meeting_with_tracking():
    """Render personal meeting AI with page visit tracking."""
    if st.session_state.get('authenticated') and st.session_state.get('user'):
        track_page_visit(st.session_state.user.get('email', ''), 'Personal Meeting AI')
    personal_meeting.render()


def render_healthcare_with_tracking():
    """Render healthcare AI with page visit tracking."""
    if st.session_state.get('authenticated') and st.session_state.get('user'):
        track_page_visit(st.session_state.user.get('email', ''), 'Healthcare AI')
    healthcare_ai.render()


def render_movie_with_tracking():
    """Render movie recommender with page visit tracking."""
    if st.session_state.get('authenticated') and st.session_state.get('user'):
        track_page_visit(st.session_state.user.get('email', ''), 'Movie Recommender')
    movie_recommender.render()


# ============================================================================
# Main Application
# ============================================================================

def main():
    """Main application entry point with authentication and page routing."""
    
    st.set_page_config(
        page_title="AI Model Hub",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Initialize session state
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "user" not in st.session_state:
        st.session_state.user = None
    if "is_admin" not in st.session_state:
        st.session_state.is_admin = False
    if "current_page" not in st.session_state:
        st.session_state.current_page = "login"
    
    # Check authentication - redirect to login if not authenticated
    if not st.session_state.authenticated:
        # Only allow login and register pages for unauthenticated users
        if st.session_state.current_page == "register":
            register.render()
        else:
            st.session_state.current_page = "login"
            login.render()
        return
    
    # Authenticated user routing
    current_page = st.session_state.current_page
    
    if current_page == "admin" and st.session_state.is_admin:
        admin_dashboard.render()
    elif current_page == "home":
        render_home_page()
    elif current_page == "resume":
        render_resume_with_tracking()
    elif current_page == "personal_meeting":
        render_personal_meeting_with_tracking()
    elif current_page == "healthcare":
        render_healthcare_with_tracking()
    elif current_page == "movie":
        render_movie_with_tracking()
    elif current_page == "login":
        # If authenticated but on login page, redirect to home
        st.session_state.current_page = "home"
        render_home_page()
    else:
        # Default to home for authenticated users
        st.session_state.current_page = "home"
        render_home_page()


if __name__ == "__main__":
    main()
