"""
Registration Page.

Allows new users to create an account with modern geometric design.
Uses CSS to style Streamlit's column container as the visible card.
"""

import streamlit as st
from utils.auth import register_user, validate_email


def render():
    """Render the registration page with visible card using CSS on Streamlit container."""
    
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
            padding-top: 40px !important;
            max-width: 100% !important;
        }
        
        /* TARGET THE MIDDLE COLUMN AS THE CARD */
        [data-testid="stHorizontalBlock"]:first-of-type > [data-testid="stColumn"]:nth-child(2) {
            background: linear-gradient(165deg, 
                rgba(12, 75, 90, 0.9) 0%, 
                rgba(10, 60, 75, 0.93) 40%,
                rgba(8, 50, 65, 0.96) 100%) !important;
            backdrop-filter: blur(25px);
            -webkit-backdrop-filter: blur(25px);
            border-radius: 16px;
            border: 1px solid rgba(0, 255, 200, 0.3);
            padding: 25px 25px 20px 25px !important;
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
        .register-title {
            text-align: center;
            font-size: 0.95rem;
            font-weight: 600;
            letter-spacing: 5px;
            color: #00ffc8;
            text-transform: uppercase;
            margin-bottom: 20px;
            text-shadow: 0 0 30px rgba(0, 255, 200, 0.4);
        }
        
        /* Style text inputs */
        .stTextInput > div > div > input {
            background: rgba(0, 40, 55, 0.95) !important;
            border: 1px solid rgba(0, 255, 200, 0.35) !important;
            border-radius: 8px !important;
            color: #ffffff !important;
            padding: 10px 14px !important;
            font-size: 0.85rem !important;
            box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.15) !important;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: #00ffc8 !important;
            box-shadow: 0 0 20px rgba(0, 255, 200, 0.25), inset 0 2px 6px rgba(0, 0, 0, 0.15) !important;
        }
        
        .stTextInput > div > div > input::placeholder {
            color: rgba(255, 255, 255, 0.5) !important;
            font-size: 0.8rem !important;
        }
        
        .stTextInput > label {
            color: rgba(0, 230, 200, 0.95) !important;
            font-size: 0.8rem !important;
            font-weight: 500 !important;
        }
        
        .stTextInput { margin-bottom: 4px !important; }
        
        /* ALL buttons base style */
        .stButton button {
            border-radius: 8px !important;
            padding: 11px !important;
            font-weight: 700 !important;
            font-size: 0.82rem !important;
            letter-spacing: 2px !important;
            text-transform: uppercase !important;
            transition: all 0.3s ease !important;
            border: none !important;
        }
        
        /* Create Account button - teal */
        .stButton button {
            background: linear-gradient(180deg, #00e6b8 0%, #00c9a0 100%) !important;
            color: #0a1929 !important;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2) !important;
        }
        
        .stButton button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 25px rgba(0, 255, 200, 0.35) !important;
            background: linear-gradient(180deg, #00ffc8 0%, #00e6b8 100%) !important;
        }
        
        /* Back button */
        .back-wrapper .stButton button {
            background: transparent !important;
            color: rgba(255, 255, 255, 0.7) !important;
            border: 1px solid rgba(255, 255, 255, 0.3) !important;
            box-shadow: none !important;
            padding: 8px 16px !important;
            letter-spacing: 1px !important;
            font-size: 0.78rem !important;
        }
        
        .back-wrapper .stButton button:hover {
            color: #00ffc8 !important;
            border-color: #00ffc8 !important;
            background: rgba(0, 255, 200, 0.1) !important;
            transform: none !important;
        }
        
        /* Requirements box */
        .requirements {
            background: rgba(0, 255, 200, 0.06);
            border: 1px solid rgba(0, 255, 200, 0.18);
            border-radius: 10px;
            padding: 10px 14px;
            margin: 12px 0;
            font-size: 0.75rem;
            color: rgba(255, 255, 255, 0.6);
            line-height: 1.6;
        }
        
        .requirements strong {
            color: #00ffc8;
            display: block;
            margin-bottom: 6px;
            font-size: 0.78rem;
        }
        
        /* Footer */
        .register-footer {
            text-align: center;
            margin-top: 14px;
            font-size: 0.75rem;
            color: rgba(255, 255, 255, 0.5);
        }
        
        /* Alerts */
        .stAlert {
            background: rgba(0, 0, 0, 0.4) !important;
            border-radius: 10px !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Layout: 3 columns - the MIDDLE column becomes our card via CSS
    col1, col2, col3 = st.columns([1.2, 1.6, 1.2])
    
    with col2:
        # Back button
        st.markdown('<div class="back-wrapper">', unsafe_allow_html=True)
        if st.button("← Back to Login", key="back_to_login"):
            st.session_state.current_page = "login"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Title
        st.markdown('<div class="register-title">Create Account</div>', unsafe_allow_html=True)
        
        # Form fields
        name = st.text_input("👤 Full Name", placeholder="Enter your name", key="reg_name")
        email = st.text_input("📧 Email", placeholder="Enter your email", key="reg_email")
        password = st.text_input("🔒 Password", type="password", placeholder="Create password", key="reg_password")
        confirm = st.text_input("🔐 Confirm Password", type="password", placeholder="Confirm password", key="reg_confirm")
        
        # Requirements
        st.markdown("""
        <div class="requirements">
            <strong>📋 Requirements</strong>
            • Name: At least 2 characters<br>
            • Email: Valid email format<br>
            • Password: At least 6 characters
        </div>
        """, unsafe_allow_html=True)
        
        # Create button
        if st.button("CREATE ACCOUNT", key="register_btn", use_container_width=True):
            errors = []
            if not name or len(name.strip()) < 2:
                errors.append("Name must be at least 2 characters")
            if not email or not validate_email(email):
                errors.append("Please enter a valid email")
            if not password or len(password) < 6:
                errors.append("Password must be at least 6 characters")
            if password != confirm:
                errors.append("Passwords do not match")
            
            if errors:
                for e in errors:
                    st.error(f"⚠️ {e}")
            else:
                success, message = register_user(name.strip(), email.strip(), password)
                if success:
                    st.success(f"✓ {message}")
                    st.session_state.current_page = "login"
                    st.rerun()
                else:
                    st.error(f"✗ {message}")
        
        # Footer
        st.markdown('<div class="register-footer">Already have an account? Go back to login</div>', unsafe_allow_html=True)
