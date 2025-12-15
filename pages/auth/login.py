"""
Login Page.

Provides user and admin authentication interface with modern geometric design.
Uses CSS to style Streamlit's column container as the visible card.
"""

import streamlit as st
from utils.auth import authenticate_user


def render():
    """Render the login page with visible card using CSS on Streamlit container."""
    
    # CSS that styles the MIDDLE COLUMN as the card
    st.markdown("""
    <style>
        /* Hide Streamlit elements */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        [data-testid="stSidebar"] {display: none !important;}
        [data-testid="stSidebarNav"] {display: none !important;}
        
        /* Geometric background */
        .stApp {
            background: 
                radial-gradient(circle at 15% 85%, rgba(0, 255, 200, 0.12) 0%, transparent 35%),
                radial-gradient(circle at 85% 15%, rgba(0, 200, 255, 0.12) 0%, transparent 35%),
                radial-gradient(circle at 50% 50%, rgba(0, 180, 180, 0.05) 0%, transparent 50%),
                linear-gradient(135deg, #0a1929 0%, #0d2847 40%, #0f3460 70%, #1a4a6e 100%);
            background-attachment: fixed;
        }
        
        /* Dot pattern overlay */
        .stApp::before {
            content: '';
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background-image: radial-gradient(circle, rgba(0,255,200,0.08) 1px, transparent 1px);
            background-size: 40px 40px;
            pointer-events: none;
            z-index: 0;
        }
        
        /* Main container */
        .block-container {
            padding-top: 60px !important;
            max-width: 100% !important;
        }
        
        /* ============================================
           TARGET THE MIDDLE COLUMN AS THE CARD
           ============================================ */
        [data-testid="stHorizontalBlock"]:first-of-type > [data-testid="stColumn"]:nth-child(2) {
            background: linear-gradient(165deg, 
                rgba(12, 75, 90, 0.9) 0%, 
                rgba(10, 60, 75, 0.93) 40%,
                rgba(8, 50, 65, 0.96) 100%) !important;
            backdrop-filter: blur(25px);
            -webkit-backdrop-filter: blur(25px);
            border-radius: 16px;
            border: 1px solid rgba(0, 255, 200, 0.3);
            padding: 30px 28px 25px 28px !important;
            margin: 0 auto;
            position: relative;
            
            /* STRONG SHADOW */
            box-shadow: 
                0 25px 60px rgba(0, 0, 0, 0.5),
                0 10px 25px rgba(0, 0, 0, 0.3),
                0 0 60px rgba(0, 255, 200, 0.08),
                inset 0 1px 0 rgba(255, 255, 255, 0.1);
        }
        
        /* Top glow accent line on card */
        [data-testid="stHorizontalBlock"]:first-of-type > [data-testid="stColumn"]:nth-child(2)::before {
            content: '';
            position: absolute;
            top: 0;
            left: 40px;
            right: 40px;
            height: 2px;
            background: linear-gradient(90deg, transparent, #00ffc8, transparent);
            border-radius: 0 0 3px 3px;
        }
        
        /* Title styling */
        .login-title {
            text-align: center;
            font-size: 1rem;
            font-weight: 600;
            letter-spacing: 6px;
            color: #00ffc8;
            text-transform: uppercase;
            margin-bottom: 25px;
            text-shadow: 0 0 30px rgba(0, 255, 200, 0.4);
        }
        
        /* Icon badge */
        .input-icon {
            width: 38px;
            height: 38px;
            background: rgba(0, 55, 70, 0.95);
            border: 1px solid rgba(0, 255, 200, 0.4);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #00ffc8;
            font-size: 1rem;
            margin-top: 2px;
            box-shadow: 0 3px 10px rgba(0, 0, 0, 0.25);
        }
        
        /* Style text inputs */
        .stTextInput > div > div > input {
            background: rgba(0, 40, 55, 0.95) !important;
            border: 1px solid rgba(0, 255, 200, 0.35) !important;
            border-radius: 8px !important;
            color: #ffffff !important;
            padding: 10px 14px !important;
            font-size: 0.9rem !important;
            height: 38px !important;
            box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.15) !important;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: #00ffc8 !important;
            box-shadow: 0 0 20px rgba(0, 255, 200, 0.25), inset 0 2px 6px rgba(0, 0, 0, 0.15) !important;
        }
        
        .stTextInput > div > div > input::placeholder {
            color: rgba(255, 255, 255, 0.5) !important;
            font-size: 0.85rem !important;
        }
        
        .stTextInput > label { display: none !important; }
        .stTextInput { margin-bottom: 0 !important; }
        
        /* Input rows spacing */
        [data-testid="stHorizontalBlock"] {
            gap: 10px !important;
            margin-bottom: 12px !important;
        }
        
        /* ALL buttons base style */
        .stButton button {
            border-radius: 8px !important;
            padding: 12px !important;
            font-weight: 700 !important;
            font-size: 0.85rem !important;
            letter-spacing: 3px !important;
            text-transform: uppercase !important;
            transition: all 0.3s ease !important;
            border: none !important;
        }
        
        /* LOGIN button - light/white */
        .stButton button[kind="secondary"],
        .stButton button:not(.register-style) {
            background: linear-gradient(180deg, #f8f8f8 0%, #e5e5e5 100%) !important;
            color: #1a1a2e !important;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2) !important;
        }
        
        .stButton button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 25px rgba(0, 255, 200, 0.35) !important;
            background: linear-gradient(180deg, #00ffc8 0%, #00e6b8 100%) !important;
            color: #0a1929 !important;
        }
        
        /* Register button wrapper */
        .register-wrapper .stButton button {
            background: linear-gradient(180deg, #00e6b8 0%, #00c9a0 100%) !important;
            color: #0a1929 !important;
        }
        
        /* Forgot password */
        .forgot-link {
            text-align: center;
            margin: 18px 0;
            font-size: 0.82rem;
            color: rgba(255, 255, 255, 0.6);
        }
        
        .forgot-link span {
            color: #00ffc8;
            cursor: pointer;
            font-weight: 600;
        }
        
        .forgot-link span:hover { text-decoration: underline; }
        
        /* Admin hint box */
        .admin-hint {
            text-align: center;
            margin-top: 20px;
            padding: 12px 16px;
            background: rgba(0, 255, 200, 0.08);
            border: 1px solid rgba(0, 255, 200, 0.2);
            border-radius: 10px;
            font-size: 0.78rem;
            color: rgba(255, 255, 255, 0.6);
        }
        
        .admin-hint strong { color: #00ffc8; }
        
        /* Alerts */
        .stAlert {
            background: rgba(0, 0, 0, 0.4) !important;
            border-radius: 10px !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Layout: 3 columns - the MIDDLE column becomes our card via CSS
    col1, col2, col3 = st.columns([1.3, 1.4, 1.3])
    
    with col2:
        # Title
        st.markdown('<div class="login-title">Member Login</div>', unsafe_allow_html=True)
        
        # Username input with icon
        c1, c2 = st.columns([0.12, 0.88])
        with c1:
            st.markdown('<div class="input-icon">👤</div>', unsafe_allow_html=True)
        with c2:
            email = st.text_input("Email", placeholder="Username", key="login_email", label_visibility="collapsed")
        
        # Password input with icon
        c1, c2 = st.columns([0.12, 0.88])
        with c1:
            st.markdown('<div class="input-icon">🔒</div>', unsafe_allow_html=True)
        with c2:
            password = st.text_input("Password", type="password", placeholder="Password", key="login_password", label_visibility="collapsed")
        
        # Login button
        login_clicked = st.button("LOGIN", key="login_btn", use_container_width=True)
        
        if login_clicked:
            if not email or not password:
                st.error("⚠️ Please enter both username and password")
            else:
                success, user_data, message = authenticate_user(email, password)
                if success:
                    st.session_state.authenticated = True
                    st.session_state.user = user_data
                    st.session_state.is_admin = user_data.get('is_admin', False)
                    st.session_state.current_page = "admin" if user_data.get('is_admin') else "home"
                    st.success(f"✓ {message}")
                    st.rerun()
                else:
                    st.error(f"✗ {message}")
        
        # Forgot password
        st.markdown('<div class="forgot-link">Forgot Password? <span>Click Here</span></div>', unsafe_allow_html=True)
        
        # Register button
        st.markdown('<div class="register-wrapper">', unsafe_allow_html=True)
        if st.button("REGISTER", key="goto_register", use_container_width=True):
            st.session_state.current_page = "register"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Admin hint
        st.markdown('<div class="admin-hint"><strong>Admin:</strong> ADMIN / admin123</div>', unsafe_allow_html=True)
