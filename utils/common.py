"""
Common utilities shared across the application.

Contains text cleaning, HTML escaping, and CSS rendering functions.
"""

import streamlit as st


def clean_text(text: str) -> str:
    """Remove control characters and problematic Unicode from text."""
    if not text:
        return ""
    
    # Remove control characters and other problematic Unicode characters
    # Keep only printable characters, newlines, tabs, and spaces
    cleaned = []
    for char in text:
        code = ord(char)
        # Allow printable ASCII, common whitespace, and safe Unicode
        if code == 9 or code == 10 or code == 13:  # tab, newline, carriage return
            cleaned.append(char)
        elif code >= 32 and code < 127:  # printable ASCII
            cleaned.append(char)
        elif code >= 160 and code < 65534:  # Extended Unicode (skip control chars 127-159 and invalid)
            cleaned.append(char)
        else:
            cleaned.append(' ')  # Replace invalid chars with space
    
    return ''.join(cleaned)


def escape_html(text: str) -> str:
    """Escape HTML special characters and remove problematic characters to prevent rendering issues."""
    if not text:
        return ""
    
    # First clean the text of problematic characters
    cleaned = clean_text(text)
    
    # Now escape HTML entities
    return (cleaned
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&#39;"))


def render_custom_css():
    """Inject custom CSS for resume recommender styling - Teal/White Professional Theme."""
    st.markdown("""
    <style>
        /* ============================================
           TEAL/WHITE PROFESSIONAL THEME
           Color Palette:
           - Primary Teal: #00a99d
           - Dark Teal: #006666
           - Light Teal: #e0f7f7
           - Background: #ffffff
           - Light Gray: #f8fafc
           - Text Dark: #1e293b
           - Text Light: #64748b
        ============================================ */
        
        /* Global page styling */
        .stApp {
            background: linear-gradient(180deg, #f8fafc 0%, #ffffff 50%, #e0f7f7 100%);
        }
        
        /* Ensure all text is visible */
        .stApp, .stApp p, .stApp span, .stApp div {
            color: #1e293b;
        }
        
        /* Main content area */
        [data-testid="stAppViewContainer"] {
            color: #1e293b;
        }
        
        /* Text input fields */
        [data-testid="stTextArea"] textarea,
        [data-testid="stTextInput"] input {
            background-color: #ffffff !important;
            color: #1e293b !important;
        }
        
        /* Main container styling */
        .main-header {
            font-size: 2.5rem;
            font-weight: 700;
            color: #006666;
            margin-bottom: 0.5rem;
            position: relative;
            display: inline-block;
        }
        
        .main-header::after {
            content: '';
            position: absolute;
            bottom: -5px;
            left: 0;
            width: 60px;
            height: 4px;
            background: linear-gradient(90deg, #00a99d, #006666);
            border-radius: 2px;
        }
        
        .sub-header {
            color: #64748b;
            font-size: 1.1rem;
            margin-bottom: 2rem;
            line-height: 1.6;
        }
        
        /* Skill pills styling */
        .skill-pill {
            display: inline-block;
            background: #00a99d;
            color: white;
            padding: 8px 16px;
            border-radius: 25px;
            margin: 4px;
            font-size: 0.85rem;
            font-weight: 500;
            box-shadow: 0 2px 8px rgba(0, 169, 157, 0.3);
            transition: all 0.3s ease;
        }
        
        .skill-pill:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0, 169, 157, 0.4);
        }
        
        .skill-pill-matched {
            background: linear-gradient(135deg, #00a99d 0%, #00c9b7 100%);
            border: 2px solid #008b8b;
        }
        
        .skill-pill-missing {
            background: #f8fafc;
            color: #006666;
            border: 2px dashed #00a99d;
            box-shadow: none;
        }
        
        /* Job card styling */
        .job-card {
            background: #ffffff;
            border-radius: 16px;
            padding: 24px;
            margin: 20px 0;
            box-shadow: 0 4px 20px rgba(0, 102, 102, 0.1);
            border-top: 4px solid #00a99d;
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }
        
        .job-card::before {
            content: '';
            position: absolute;
            top: 0;
            right: 0;
            width: 100px;
            height: 100px;
            background: radial-gradient(circle at top right, rgba(0, 169, 157, 0.1), transparent);
            pointer-events: none;
        }
        
        .job-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 8px 30px rgba(0, 102, 102, 0.15);
        }
        
        .job-title {
            font-size: 1.4rem;
            font-weight: 600;
            color: #006666;
            margin-bottom: 8px;
        }
        
        .job-score {
            font-size: 1.1rem;
            font-weight: 700;
            color: #ffffff;
            background: linear-gradient(135deg, #00a99d, #006666);
            padding: 6px 16px;
            border-radius: 20px;
        }
        
        .job-description {
            color: #64748b;
            font-size: 0.95rem;
            margin: 12px 0;
            line-height: 1.6;
        }
        
        /* Quick profile card */
        .profile-card {
            background: #ffffff;
            border-radius: 16px;
            padding: 24px;
            margin: 15px 0;
            box-shadow: 0 4px 20px rgba(0, 102, 102, 0.08);
            border: 1px solid #e0f7f7;
            text-align: center;
            transition: all 0.3s ease;
        }
        
        .profile-card:hover {
            border-color: #00a99d;
            box-shadow: 0 6px 25px rgba(0, 102, 102, 0.12);
        }
        
        .profile-stat {
            text-align: center;
            padding: 10px;
        }
        
        .profile-stat-value {
            font-size: 2.2rem;
            font-weight: 700;
            color: #00a99d;
            line-height: 1.2;
        }
        
        .profile-stat-label {
            font-size: 0.85rem;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-top: 8px;
        }
        
        /* Project snippet */
        .project-snippet {
            background: #f8fafc;
            border-radius: 12px;
            padding: 16px 20px;
            margin: 10px 0;
            border-left: 4px solid #00a99d;
            font-size: 0.9rem;
            color: #1e293b;
            line-height: 1.6;
            transition: all 0.3s ease;
        }
        
        .project-snippet:hover {
            background: #e0f7f7;
            border-left-color: #006666;
        }
        
        /* Upskilling suggestion */
        .upskill-item {
            background: linear-gradient(135deg, #e0f7f7 0%, #f0fffe 100%);
            border-radius: 12px;
            padding: 14px 20px;
            margin: 8px 0;
            font-size: 0.95rem;
            color: #006666;
            border: 1px solid rgba(0, 169, 157, 0.3);
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        /* Section headers */
        .section-header {
            font-size: 1.3rem;
            font-weight: 600;
            color: #006666;
            margin: 24px 0 12px 0;
            padding-bottom: 10px;
            border-bottom: 3px solid #00a99d;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        /* Explanation box */
        .explain-box {
            background: #e0f7f7;
            border-radius: 12px;
            padding: 18px;
            margin-top: 12px;
            font-size: 0.9rem;
            color: #006666;
            border: 1px solid rgba(0, 169, 157, 0.3);
        }
        
        /* Warning/info boxes */
        .warning-box {
            background: #fef9e7;
            border-radius: 12px;
            padding: 16px 20px;
            border-left: 4px solid #f1c40f;
            margin: 12px 0;
            color: #7d6608;
        }
        
        /* Streamlit element overrides */
        .stButton > button {
            background: linear-gradient(135deg, #00a99d 0%, #006666 100%);
            color: white;
            border: none;
            border-radius: 10px;
            padding: 12px 24px;
            font-weight: 600;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0, 169, 157, 0.3);
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 169, 157, 0.4);
        }
        
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #00a99d 0%, #008b8b 100%);
        }
        
        /* File uploader styling */
        .stFileUploader {
            border: 2px dashed #00a99d;
            border-radius: 12px;
            padding: 20px;
            background: #f8fafc;
        }
        
        .stFileUploader:hover {
            border-color: #006666;
            background: #e0f7f7;
        }
        
        /* Text area styling */
        .stTextArea textarea {
            border: 2px solid #e0f7f7;
            border-radius: 10px;
            background: #ffffff !important;
            color: #1e293b !important;
            transition: all 0.3s ease;
        }
        
        .stTextArea textarea:focus {
            border-color: #00a99d;
            box-shadow: 0 0 0 3px rgba(0, 169, 157, 0.2);
        }
        
        .stTextArea textarea:disabled {
            background: #f8fafc !important;
            color: #1e293b !important;
            opacity: 1 !important;
        }
        
        /* Expander styling */
        .streamlit-expanderHeader {
            background: #f8fafc;
            border-radius: 10px;
            border: 1px solid #e0f7f7;
            color: #006666;
        }
        
        .streamlit-expanderHeader:hover {
            background: #e0f7f7;
            border-color: #00a99d;
        }
        
        /* Sidebar styling */
        /* Hide default Streamlit page navigation */
        [data-testid="stSidebarNav"] {display: none !important;}
        
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #006666 0%, #004d4d 100%);
        }
        
        [data-testid="stSidebar"] .stMarkdown {
            color: #ffffff;
        }
        
        [data-testid="stSidebar"] .stButton > button {
            background: rgba(255, 255, 255, 0.15);
            border: 1px solid rgba(255, 255, 255, 0.3);
            color: white;
        }
        
        [data-testid="stSidebar"] .stButton > button:hover {
            background: rgba(255, 255, 255, 0.25);
        }
        
        /* Info/success/warning message boxes */
        .stAlert {
            border-radius: 12px;
            border: none;
        }
        
        /* Tabs styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
        }
        
        .stTabs [data-baseweb="tab"] {
            background: #f8fafc;
            border-radius: 10px 10px 0 0;
            border: 1px solid #e0f7f7;
            color: #64748b;
        }
        
        .stTabs [aria-selected="true"] {
            background: #00a99d;
            color: white;
            border-color: #00a99d;
        }
        
        /* Download button */
        .stDownloadButton > button {
            background: linear-gradient(135deg, #006666 0%, #004d4d 100%);
        }
        
        /* Spinner */
        .stSpinner > div {
            border-top-color: #00a99d !important;
        }
        
        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        
        /* Custom scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: #f8fafc;
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb {
            background: #00a99d;
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: #006666;
        }
        
        /* ============================================
           NEW FEATURES - ATS, SALARY, ANALYTICS
           ============================================ */
        
        /* ATS Score Card */
        .ats-score-container {
            background: white;
            border-radius: 16px;
            padding: 25px;
            box-shadow: 0 4px 20px rgba(0, 102, 102, 0.08);
            border: 1px solid #e0f7f7;
            margin-bottom: 20px;
        }
        
        .ats-score-circle {
            width: 120px;
            height: 120px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2rem;
            font-weight: 700;
            margin: 0 auto 15px;
            border: 6px solid;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        }
        
        .ats-score-text {
            text-align: center;
            font-size: 0.9rem;
            color: #64748b;
            margin-bottom: 20px;
        }
        
        .ats-score-rating {
            text-align: center;
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 10px;
        }
        
        .ats-recommendations {
            margin-top: 15px;
        }
        
        .ats-recommendation-item {
            padding: 10px 15px;
            margin: 8px 0;
            background: #f8fafc;
            border-left: 4px solid #00a99d;
            border-radius: 6px;
            font-size: 0.9rem;
            line-height: 1.5;
        }
        
        .ats-recommendation-high {
            border-left-color: #ef4444;
            background: #fef2f2;
        }
        
        .ats-recommendation-medium {
            border-left-color: #f59e0b;
            background: #fffbeb;
        }
        
        .ats-breakdown-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 0;
            border-bottom: 1px solid #e0f7f7;
        }
        
        .ats-breakdown-label {
            color: #64748b;
            font-size: 0.9rem;
        }
        
        .ats-breakdown-score {
            font-weight: 600;
            color: #006666;
        }
        
        /* Salary Card */
        .salary-card {
            background: linear-gradient(135deg, #e0f7f7 0%, #f0fffe 100%);
            border: 2px solid #00a99d;
            border-radius: 16px;
            padding: 25px;
            text-align: center;
            box-shadow: 0 4px 20px rgba(0, 102, 102, 0.1);
            margin-bottom: 20px;
        }
        
        .salary-label {
            font-size: 0.9rem;
            color: #64748b;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 1px;
            font-weight: 600;
        }
        
        .salary-range {
            font-size: 2.5rem;
            font-weight: 700;
            color: #006666;
            margin: 15px 0;
            line-height: 1.2;
        }
        
        .salary-median {
            font-size: 1.1rem;
            color: #00a99d;
            margin-top: 10px;
        }
        
        .salary-confidence {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
            margin-top: 10px;
            text-transform: uppercase;
        }
        
        .salary-confidence-high {
            background: #d1fae5;
            color: #065f46;
        }
        
        .salary-confidence-medium {
            background: #fef3c7;
            color: #92400e;
        }
        
        .salary-confidence-low {
            background: #fee2e2;
            color: #991b1b;
        }
        
        .salary-factors {
            display: flex;
            gap: 10px;
            justify-content: center;
            flex-wrap: wrap;
            margin-top: 15px;
        }
        
        .salary-factor-badge {
            background: white;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.85rem;
            color: #006666;
            border: 1px solid #00a99d;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
        }
        
        .salary-insights {
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #00a99d;
        }
        
        .salary-insight-item {
            font-size: 0.9rem;
            color: #006666;
            padding: 5px 0;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        /* Analytics Dashboard */
        .analytics-dashboard {
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 8px 30px rgba(0, 102, 102, 0.1);
            margin: 30px 0;
            border: 1px solid #e0f7f7;
        }
        
        .analytics-header {
            text-align: center;
            margin-bottom: 30px;
        }
        
        .analytics-title {
            font-size: 1.8rem;
            font-weight: 700;
            color: #006666;
            margin-bottom: 10px;
        }
        
        .analytics-subtitle {
            font-size: 1rem;
            color: #64748b;
        }
        
        .metric-card {
            background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
            border-radius: 12px;
            padding: 20px;
            text-align: center;
            border: 1px solid #e0f7f7;
            transition: all 0.3s ease;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
        }
        
        .metric-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 25px rgba(0, 102, 102, 0.15);
            border-color: #00a99d;
        }
        
        .metric-icon {
            font-size: 2rem;
            margin-bottom: 10px;
        }
        
        .metric-value {
            font-size: 2.2rem;
            font-weight: 700;
            color: #00a99d;
            line-height: 1.2;
            margin: 10px 0;
        }
        
        .metric-label {
            font-size: 0.9rem;
            color: #64748b;
            margin-top: 5px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .metric-trend {
            font-size: 0.85rem;
            color: #10b981;
            margin-top: 5px;
            font-weight: 500;
        }
        
        .metric-trend-down {
            color: #ef4444;
        }
        
        .metric-sublabel {
            font-size: 0.8rem;
            color: #94a3b8;
            margin-top: 5px;
        }
        
        /* Roadmap Timeline */
        .roadmap-container {
            margin-top: 25px;
        }
        
        .roadmap-item {
            background: #f8fafc;
            border-left: 4px solid #00a99d;
            border-radius: 8px;
            padding: 15px 20px;
            margin: 12px 0;
            position: relative;
        }
        
        .roadmap-item-high {
            border-left-color: #ef4444;
            background: #fef2f2;
        }
        
        .roadmap-item-medium {
            border-left-color: #f59e0b;
            background: #fffbeb;
        }
        
        .roadmap-timeline {
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: #00a99d;
            font-weight: 600;
            margin-bottom: 5px;
        }
        
        .roadmap-action {
            font-size: 1rem;
            font-weight: 600;
            color: #1e293b;
            margin-bottom: 5px;
        }
        
        .roadmap-details {
            font-size: 0.85rem;
            color: #64748b;
            line-height: 1.5;
        }
        
        .roadmap-badges {
            display: flex;
            gap: 8px;
            margin-top: 8px;
        }
        
        .roadmap-badge {
            font-size: 0.7rem;
            padding: 3px 10px;
            border-radius: 12px;
            font-weight: 500;
        }
        
        .roadmap-badge-impact {
            background: #dbeafe;
            color: #1e40af;
        }
        
        .roadmap-badge-effort {
            background: #e0e7ff;
            color: #4338ca;
        }
        
        /* Skill Gap Analysis */
        .skill-gap-section {
            margin: 20px 0;
        }
        
        .skill-gap-header {
            font-size: 1.1rem;
            font-weight: 600;
            color: #006666;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #e0f7f7;
        }
        
        .skill-gap-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 15px;
            margin: 8px 0;
            background: #f8fafc;
            border-radius: 8px;
            border-left: 3px solid #00a99d;
        }
        
        .skill-gap-name {
            font-weight: 500;
            color: #1e293b;
            flex: 1;
        }
        
        .skill-gap-priority {
            font-size: 0.75rem;
            padding: 4px 10px;
            border-radius: 12px;
            font-weight: 600;
            margin-left: 10px;
        }
        
        .priority-high {
            background: #fee2e2;
            color: #991b1b;
        }
        
        .priority-medium {
            background: #fef3c7;
            color: #92400e;
        }
        
        .priority-low {
            background: #dbeafe;
            color: #1e40af;
        }
        
        /* Market Insights */
        .market-insight-card {
            background: linear-gradient(135deg, #f0fffe 0%, #e0f7f7 100%);
            border-radius: 12px;
            padding: 20px;
            margin: 15px 0;
            border: 1px solid #00a99d;
        }
        
        .market-demand-badge {
            display: inline-block;
            padding: 8px 20px;
            border-radius: 25px;
            font-size: 0.9rem;
            font-weight: 600;
            margin-bottom: 10px;
        }
        
        .trending-skill-item {
            background: white;
            padding: 12px 15px;
            margin: 8px 0;
            border-radius: 8px;
            border-left: 3px solid #10b981;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
        }
        
        .trending-skill-name {
            font-weight: 600;
            color: #006666;
            margin-bottom: 4px;
        }
        
        .trending-skill-reason {
            font-size: 0.85rem;
            color: #64748b;
        }
    </style>
    """, unsafe_allow_html=True)


def render_hub_css():
    """Inject custom CSS for the AI Model Hub home page - Futuristic HUD Theme."""
    st.markdown("""
    <style>
        /* ============================================
           FUTURISTIC HUD THEME - DARK CYBER AESTHETIC
           ============================================ */
        
        /* Hide Streamlit defaults */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* ============================================
           BACKGROUND - DARK WITH GRID
           ============================================ */
        .stApp {
            background: 
                /* Scanline effect */
                repeating-linear-gradient(
                    0deg,
                    transparent,
                    transparent 2px,
                    rgba(0, 255, 255, 0.01) 2px,
                    rgba(0, 255, 255, 0.01) 4px
                ),
                /* Grid pattern */
                linear-gradient(rgba(0, 255, 255, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 255, 255, 0.03) 1px, transparent 1px),
                /* Cyan glow spots */
                radial-gradient(ellipse at 20% 20%, rgba(0, 255, 255, 0.08) 0%, transparent 40%),
                radial-gradient(ellipse at 80% 80%, rgba(0, 255, 255, 0.06) 0%, transparent 40%),
                radial-gradient(ellipse at 50% 50%, rgba(0, 100, 100, 0.05) 0%, transparent 50%),
                /* Base dark */
                linear-gradient(180deg, #000000 0%, #001a1a 50%, #000d0d 100%);
            background-size: 100% 100%, 50px 50px, 50px 50px, 100% 100%, 100% 100%, 100% 100%, 100% 100%;
            background-attachment: fixed;
            min-height: 100vh;
        }
        
        /* ============================================
           SIDEBAR - CYBER PANEL
           ============================================ */
        /* Hide default Streamlit page navigation */
        [data-testid="stSidebarNav"] {display: none !important;}
        
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, 
                rgba(0, 20, 20, 0.98) 0%, 
                rgba(0, 10, 10, 0.98) 100%) !important;
            border-right: 1px solid rgba(0, 255, 255, 0.3) !important;
            box-shadow: 0 0 30px rgba(0, 255, 255, 0.1) !important;
        }
        
        [data-testid="stSidebar"]::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 2px;
            background: linear-gradient(90deg, transparent, #00ffff, transparent);
        }
        
        [data-testid="stSidebar"] .stButton button {
            background: transparent !important;
            border: 1px solid #00ffff !important;
            color: #00ffff !important;
            text-shadow: 0 0 10px #00ffff;
            box-shadow: 0 0 20px rgba(0, 255, 255, 0.2), inset 0 0 20px rgba(0, 255, 255, 0.05);
            font-family: 'Courier New', monospace !important;
            letter-spacing: 2px !important;
            text-transform: uppercase !important;
        }
        
        [data-testid="stSidebar"] .stButton button:hover {
            background: rgba(0, 255, 255, 0.1) !important;
            box-shadow: 0 0 40px rgba(0, 255, 255, 0.4), inset 0 0 30px rgba(0, 255, 255, 0.1);
        }
        
        /* ============================================
           HUD HERO SECTION
           ============================================ */
        .hud-hero {
            position: relative;
            text-align: center;
            padding: 50px 40px;
            margin-bottom: 40px;
            background: 
                linear-gradient(135deg, rgba(0, 255, 255, 0.05) 0%, transparent 50%),
                linear-gradient(225deg, rgba(0, 255, 255, 0.05) 0%, transparent 50%),
                rgba(0, 20, 20, 0.6);
            border: 1px solid rgba(0, 255, 255, 0.3);
            border-radius: 0;
            clip-path: polygon(
                0 0, 
                calc(100% - 30px) 0, 
                100% 30px, 
                100% 100%, 
                30px 100%, 
                0 calc(100% - 30px)
            );
        }
        
        .hud-hero::before {
            content: '';
            position: absolute;
            top: -1px;
            left: -1px;
            right: -1px;
            bottom: -1px;
            background: linear-gradient(135deg, #00ffff, transparent 30%, transparent 70%, #00ffff);
            clip-path: polygon(
                0 0, 
                calc(100% - 30px) 0, 
                100% 30px, 
                100% 100%, 
                30px 100%, 
                0 calc(100% - 30px)
            );
            z-index: -1;
            opacity: 0.5;
        }
        
        /* Corner decorations */
        .hud-hero::after {
            content: '◇';
            position: absolute;
            top: 10px;
            right: 40px;
            font-size: 1.5rem;
            color: #00ffff;
            text-shadow: 0 0 20px #00ffff;
            animation: pulse 2s ease-in-out infinite;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        @keyframes glow {
            0%, 100% { text-shadow: 0 0 20px #00ffff, 0 0 40px #00ffff, 0 0 60px #00ffff; }
            50% { text-shadow: 0 0 30px #00ffff, 0 0 60px #00ffff, 0 0 90px #00ffff; }
        }
        
        .hub-title {
            font-family: 'Courier New', monospace;
            font-size: 3rem;
            font-weight: 700;
            color: #00ffff;
            text-transform: uppercase;
            letter-spacing: 10px;
            margin-bottom: 20px;
            text-shadow: 0 0 20px #00ffff, 0 0 40px #00ffff;
            animation: glow 3s ease-in-out infinite;
        }
        
        .hub-subtitle {
            font-family: 'Courier New', monospace;
            font-size: 1rem;
            color: rgba(0, 255, 255, 0.7);
            letter-spacing: 3px;
            max-width: 700px;
            margin: 0 auto;
            line-height: 1.8;
        }
        
        .status-indicator {
            display: inline-block;
            margin-top: 20px;
            padding: 8px 20px;
            border: 1px solid rgba(0, 255, 255, 0.5);
            color: #00ffff;
            font-family: 'Courier New', monospace;
            font-size: 0.8rem;
            letter-spacing: 3px;
            text-transform: uppercase;
        }
        
        .status-indicator::before {
            content: '● ';
            color: #00ff00;
            animation: blink 1s infinite;
        }
        
        @keyframes blink {
            0%, 50% { opacity: 1; }
            51%, 100% { opacity: 0.3; }
        }
        
        /* ============================================
           SECTION TITLE - HUD STYLE
           ============================================ */
        .section-title {
            font-family: 'Courier New', monospace;
            font-size: 1.3rem;
            font-weight: 600;
            color: #00ffff;
            text-transform: uppercase;
            letter-spacing: 5px;
            margin: 40px 0 30px 0;
            text-align: center;
            position: relative;
            padding-bottom: 15px;
        }
        
        .section-title::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 50%;
            transform: translateX(-50%);
            width: 200px;
            height: 1px;
            background: linear-gradient(90deg, transparent, #00ffff, transparent);
        }
        
        .section-title::before {
            content: '//';
            color: rgba(0, 255, 255, 0.5);
            margin-right: 10px;
        }
        
        /* ============================================
           MODEL CARDS - HUD PANELS
           ============================================ */
        .model-card {
            position: relative;
            background: 
                linear-gradient(135deg, rgba(0, 255, 255, 0.03) 0%, transparent 50%),
                rgba(0, 20, 20, 0.8);
            border: 1px solid rgba(0, 255, 255, 0.3);
            padding: 30px 25px;
            text-align: center;
            transition: all 0.3s ease;
            min-height: 300px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            clip-path: polygon(
                0 0, 
                calc(100% - 20px) 0, 
                100% 20px, 
                100% 100%, 
                20px 100%, 
                0 calc(100% - 20px)
            );
        }
        
        .model-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 2px;
            background: linear-gradient(90deg, #00ffff, transparent);
        }
        
        .model-card::after {
            content: '';
            position: absolute;
            bottom: 0;
            right: 0;
            width: 2px;
            height: 100%;
            background: linear-gradient(180deg, transparent, #00ffff);
        }
        
        .model-card:hover {
            border-color: #00ffff;
            box-shadow: 
                0 0 30px rgba(0, 255, 255, 0.3),
                inset 0 0 30px rgba(0, 255, 255, 0.05);
            transform: scale(1.02);
        }
        
        .model-card.active {
            border-color: #00ff00;
            box-shadow: 0 0 40px rgba(0, 255, 0, 0.2);
        }
        
        .model-card.active::before {
            background: linear-gradient(90deg, #00ff00, transparent);
        }
        
        .model-card.coming-soon {
            opacity: 0.6;
        }
        
        .model-icon {
            font-size: 3rem;
            margin-bottom: 15px;
            filter: drop-shadow(0 0 10px rgba(0, 255, 255, 0.5));
        }
        
        .model-title {
            font-family: 'Courier New', monospace;
            font-size: 1.2rem;
            font-weight: 700;
            color: #00ffff;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-bottom: 15px;
            text-shadow: 0 0 10px rgba(0, 255, 255, 0.5);
        }
        
        .model-desc {
            font-size: 0.85rem;
            color: rgba(0, 255, 255, 0.6);
            line-height: 1.7;
            margin-bottom: 20px;
        }
        
        /* Status Badges */
        .status-badge {
            display: inline-block;
            padding: 6px 16px;
            font-family: 'Courier New', monospace;
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 2px;
        }
        
        .status-active {
            background: transparent;
            border: 1px solid #00ff00;
            color: #00ff00;
            text-shadow: 0 0 10px #00ff00;
            box-shadow: 0 0 20px rgba(0, 255, 0, 0.2);
        }
        
        .status-coming-soon {
            background: transparent;
            border: 1px solid rgba(0, 255, 255, 0.3);
            color: rgba(0, 255, 255, 0.5);
        }
        
        /* ============================================
           STATS PANEL - HUD METRICS
           ============================================ */
        .stats-panel {
            display: flex;
            justify-content: center;
            gap: 40px;
            flex-wrap: wrap;
            padding: 30px;
            margin-top: 40px;
            background: rgba(0, 20, 20, 0.6);
            border: 1px solid rgba(0, 255, 255, 0.2);
            position: relative;
        }
        
        .stats-panel::before {
            content: 'SYSTEM METRICS';
            position: absolute;
            top: -10px;
            left: 20px;
            background: #000;
            padding: 0 10px;
            font-family: 'Courier New', monospace;
            font-size: 0.7rem;
            color: #00ffff;
            letter-spacing: 2px;
        }
        
        .stat-item {
            text-align: center;
            padding: 15px 25px;
            border: 1px solid rgba(0, 255, 255, 0.2);
            background: rgba(0, 255, 255, 0.02);
            min-width: 120px;
        }
        
        .stat-value {
            font-family: 'Courier New', monospace;
            font-size: 2.5rem;
            font-weight: 700;
            color: #00ffff;
            text-shadow: 0 0 20px #00ffff;
            line-height: 1;
        }
        
        .stat-label {
            font-family: 'Courier New', monospace;
            font-size: 0.7rem;
            color: rgba(0, 255, 255, 0.6);
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 8px;
        }
        
        /* ============================================
           BUTTONS - CYBER STYLE
           ============================================ */
        .stButton > button {
            font-family: 'Courier New', monospace !important;
            background: transparent !important;
            border: 1px solid #00ffff !important;
            color: #00ffff !important;
            border-radius: 0 !important;
            padding: 12px 30px !important;
            font-weight: 600 !important;
            letter-spacing: 2px !important;
            text-transform: uppercase !important;
            transition: all 0.3s ease !important;
            position: relative;
            overflow: hidden;
        }
        
        .stButton > button::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(0, 255, 255, 0.2), transparent);
            transition: left 0.5s ease;
        }
        
        .stButton > button:hover {
            background: rgba(0, 255, 255, 0.1) !important;
            box-shadow: 0 0 30px rgba(0, 255, 255, 0.3), inset 0 0 20px rgba(0, 255, 255, 0.1) !important;
            text-shadow: 0 0 10px #00ffff;
        }
        
        .stButton > button:hover::before {
            left: 100%;
        }
        
        /* ============================================
           FOOTER - TERMINAL STYLE
           ============================================ */
        .hub-footer {
            text-align: center;
            padding: 30px;
            margin-top: 50px;
            border-top: 1px solid rgba(0, 255, 255, 0.2);
            font-family: 'Courier New', monospace;
        }
        
        .hub-footer p {
            color: rgba(0, 255, 255, 0.4);
            font-size: 0.8rem;
            letter-spacing: 2px;
            margin: 5px 0;
        }
        
        .hub-footer .highlight {
            color: #00ffff;
        }
        
        /* ============================================
           DECORATIVE ELEMENTS
           ============================================ */
        .corner-decoration {
            position: fixed;
            font-family: 'Courier New', monospace;
            font-size: 0.7rem;
            color: rgba(0, 255, 255, 0.3);
            letter-spacing: 1px;
        }
        
        .corner-tl { top: 10px; left: 10px; }
        .corner-tr { top: 10px; right: 10px; }
        .corner-bl { bottom: 10px; left: 10px; }
        .corner-br { bottom: 10px; right: 10px; }
    </style>
    """, unsafe_allow_html=True)

