"""
Admin Dashboard Page.

Provides user management and analytics for administrators.
Modern abstract design with wave patterns and glassmorphism.
"""

import streamlit as st
import pandas as pd
from utils.auth import (
    get_all_users,
    update_user,
    delete_user,
    get_analytics_summary,
    get_user_page_visits
)


def render_admin_css():
    """Render custom CSS for admin dashboard with modern abstract design."""
    st.markdown("""
    <style>
        /* ============================================
           HIDE STREAMLIT DEFAULTS
           ============================================ */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* ============================================
           ABSTRACT WAVE BACKGROUND
           ============================================ */
        .stApp {
            background: 
                /* Magenta wave - top right */
                radial-gradient(ellipse 80% 50% at 90% 10%, rgba(217, 70, 239, 0.15) 0%, transparent 50%),
                /* Cyan wave - bottom left */
                radial-gradient(ellipse 70% 60% at 10% 90%, rgba(34, 211, 238, 0.12) 0%, transparent 50%),
                /* Purple glow - center */
                radial-gradient(ellipse 60% 40% at 50% 50%, rgba(168, 85, 247, 0.08) 0%, transparent 60%),
                /* Base gradient */
                linear-gradient(160deg, #0a0e27 0%, #0d1b2a 30%, #1a1a3e 60%, #0f172a 100%);
            background-attachment: fixed;
            min-height: 100vh;
        }
        
        /* Flowing wave decoration */
        .stApp::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: 
                /* Wave 1 - Magenta ribbon */
                linear-gradient(135deg, 
                    transparent 0%, 
                    transparent 40%, 
                    rgba(217, 70, 239, 0.06) 45%, 
                    rgba(217, 70, 239, 0.12) 50%, 
                    rgba(217, 70, 239, 0.06) 55%, 
                    transparent 60%, 
                    transparent 100%),
                /* Wave 2 - Teal ribbon */
                linear-gradient(145deg, 
                    transparent 0%, 
                    transparent 55%, 
                    rgba(34, 211, 238, 0.05) 60%, 
                    rgba(34, 211, 238, 0.1) 65%, 
                    rgba(34, 211, 238, 0.05) 70%, 
                    transparent 75%, 
                    transparent 100%);
            pointer-events: none;
            z-index: 0;
        }
        
        /* Subtle grid pattern */
        .stApp::after {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background-image: 
                linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px);
            background-size: 60px 60px;
            pointer-events: none;
            z-index: 0;
        }
        
        /* ============================================
           SIDEBAR STYLING
           ============================================ */
        /* Hide default Streamlit page navigation */
        [data-testid="stSidebarNav"] {display: none !important;}
        
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, 
                rgba(15, 23, 42, 0.98) 0%, 
                rgba(10, 14, 39, 0.98) 100%) !important;
            border-right: 1px solid rgba(217, 70, 239, 0.2);
        }
        
        [data-testid="stSidebar"] .stButton button {
            background: linear-gradient(135deg, #d946ef 0%, #a855f7 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 20px rgba(217, 70, 239, 0.3) !important;
        }
        
        [data-testid="stSidebar"] .stButton button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 30px rgba(217, 70, 239, 0.5) !important;
        }
        
        /* ============================================
           ADMIN HEADER
           ============================================ */
        .admin-header {
            background: linear-gradient(135deg, 
                rgba(217, 70, 239, 0.9) 0%, 
                rgba(168, 85, 247, 0.9) 50%, 
                rgba(139, 92, 246, 0.9) 100%);
            padding: 40px 50px;
            border-radius: 20px;
            margin-bottom: 35px;
            text-align: center;
            position: relative;
            overflow: hidden;
            box-shadow: 
                0 20px 60px rgba(217, 70, 239, 0.3),
                0 0 100px rgba(168, 85, 247, 0.2),
                inset 0 1px 0 rgba(255, 255, 255, 0.2);
        }
        
        /* Decorative wave on header */
        .admin-header::before {
            content: '';
            position: absolute;
            top: -50%;
            right: -20%;
            width: 60%;
            height: 200%;
            background: linear-gradient(45deg, transparent, rgba(255,255,255,0.1), transparent);
            transform: rotate(30deg);
        }
        
        .admin-header::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #22d3ee, #d946ef, #22d3ee);
        }
        
        .admin-title {
            font-size: 2.8rem;
            font-weight: 800;
            color: white;
            margin-bottom: 12px;
            letter-spacing: 3px;
            text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
            position: relative;
            z-index: 1;
        }
        
        .admin-subtitle {
            color: rgba(255, 255, 255, 0.9);
            font-size: 1.15rem;
            letter-spacing: 1px;
            position: relative;
            z-index: 1;
        }
        
        /* ============================================
           STATS CARDS - GLASSMORPHISM
           ============================================ */
        .stat-card {
            background: linear-gradient(145deg, 
                rgba(255, 255, 255, 0.08) 0%, 
                rgba(255, 255, 255, 0.03) 100%);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border-radius: 18px;
            padding: 28px 24px;
            text-align: center;
            border: 1px solid rgba(255, 255, 255, 0.1);
            position: relative;
            overflow: hidden;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        .stat-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, #22d3ee, #d946ef);
            opacity: 0;
            transition: opacity 0.3s ease;
        }
        
        .stat-card:hover {
            transform: translateY(-8px);
            border-color: rgba(217, 70, 239, 0.4);
            box-shadow: 
                0 20px 50px rgba(217, 70, 239, 0.2),
                0 0 40px rgba(34, 211, 238, 0.1);
        }
        
        .stat-card:hover::before {
            opacity: 1;
        }
        
        .stat-icon {
            font-size: 2rem;
            margin-bottom: 12px;
            display: block;
        }
        
        .stat-value {
            font-size: 3rem;
            font-weight: 800;
            background: linear-gradient(135deg, #22d3ee 0%, #d946ef 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            line-height: 1.1;
        }
        
        .stat-label {
            color: rgba(255, 255, 255, 0.6);
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-top: 10px;
            font-weight: 500;
        }
        
        /* Alternate card colors */
        .stat-card.cyan .stat-value {
            background: linear-gradient(135deg, #22d3ee 0%, #06b6d4 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .stat-card.purple .stat-value {
            background: linear-gradient(135deg, #a855f7 0%, #7c3aed 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .stat-card.magenta .stat-value {
            background: linear-gradient(135deg, #d946ef 0%, #c026d3 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        /* ============================================
           SECTION HEADERS
           ============================================ */
        .section-header {
            font-size: 1.5rem;
            font-weight: 700;
            color: white;
            margin: 35px 0 25px 0;
            padding-bottom: 15px;
            position: relative;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .section-header::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            width: 100px;
            height: 3px;
            background: linear-gradient(90deg, #d946ef, #22d3ee);
            border-radius: 2px;
        }
        
        /* ============================================
           TABS STYLING
           ============================================ */
        .stTabs [data-baseweb="tab-list"] {
            background: rgba(255, 255, 255, 0.03);
            border-radius: 12px;
            padding: 5px;
            gap: 8px;
        }
        
        .stTabs [data-baseweb="tab"] {
            background: transparent !important;
            color: rgba(255, 255, 255, 0.6) !important;
            border-radius: 8px !important;
            padding: 12px 24px !important;
            font-weight: 500 !important;
            transition: all 0.3s ease !important;
        }
        
        .stTabs [data-baseweb="tab"]:hover {
            background: rgba(255, 255, 255, 0.05) !important;
            color: white !important;
        }
        
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, rgba(217, 70, 239, 0.3) 0%, rgba(168, 85, 247, 0.3) 100%) !important;
            color: white !important;
            border: 1px solid rgba(217, 70, 239, 0.5) !important;
        }
        
        .stTabs [data-baseweb="tab-highlight"] {
            display: none !important;
        }
        
        .stTabs [data-baseweb="tab-border"] {
            display: none !important;
        }
        
        /* ============================================
           TABLE STYLING
           ============================================ */
        .stDataFrame {
            border-radius: 16px !important;
            overflow: hidden !important;
        }
        
        .stDataFrame [data-testid="stDataFrameContainer"] {
            background: rgba(255, 255, 255, 0.03) !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-radius: 16px !important;
        }
        
        /* ============================================
           USER CARD
           ============================================ */
        .user-card {
            background: linear-gradient(145deg, 
                rgba(255, 255, 255, 0.06) 0%, 
                rgba(255, 255, 255, 0.02) 100%);
            backdrop-filter: blur(10px);
            border-radius: 14px;
            padding: 22px;
            margin-bottom: 15px;
            border: 1px solid rgba(217, 70, 239, 0.2);
            transition: all 0.3s ease;
        }
        
        .user-card:hover {
            border-color: rgba(217, 70, 239, 0.5);
            box-shadow: 0 10px 30px rgba(217, 70, 239, 0.15);
        }
        
        .user-name {
            font-size: 1.25rem;
            font-weight: 700;
            color: white;
            margin-bottom: 6px;
        }
        
        .user-email {
            color: #22d3ee;
            font-size: 0.95rem;
            font-weight: 500;
        }
        
        .user-meta {
            color: rgba(255, 255, 255, 0.4);
            font-size: 0.85rem;
            margin-top: 8px;
        }
        
        /* ============================================
           BUTTONS
           ============================================ */
        .stButton button {
            background: linear-gradient(135deg, 
                rgba(255, 255, 255, 0.1) 0%, 
                rgba(255, 255, 255, 0.05) 100%) !important;
            border: 1px solid rgba(255, 255, 255, 0.2) !important;
            color: white !important;
            border-radius: 10px !important;
            padding: 12px 24px !important;
            font-weight: 600 !important;
            transition: all 0.3s ease !important;
        }
        
        .stButton button:hover {
            background: linear-gradient(135deg, #d946ef 0%, #a855f7 100%) !important;
            border-color: transparent !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 25px rgba(217, 70, 239, 0.4) !important;
        }
        
        /* ============================================
           INPUTS
           ============================================ */
        .stTextInput input {
            background: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
            border-radius: 10px !important;
            color: white !important;
            padding: 14px 18px !important;
        }
        
        .stTextInput input:focus {
            border-color: #d946ef !important;
            box-shadow: 0 0 20px rgba(217, 70, 239, 0.2) !important;
        }
        
        .stSelectbox [data-baseweb="select"] {
            background: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
            border-radius: 10px !important;
        }
        
        /* ============================================
           EXPANDER
           ============================================ */
        .streamlit-expanderHeader {
            background: rgba(255, 255, 255, 0.03) !important;
            border-radius: 10px !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
        }
        
        .streamlit-expanderHeader:hover {
            border-color: rgba(217, 70, 239, 0.3) !important;
        }
        
        /* ============================================
           ALERTS
           ============================================ */
        .stAlert {
            background: rgba(255, 255, 255, 0.05) !important;
            border-radius: 12px !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
        }
        
        /* ============================================
           FOOTER
           ============================================ */
        .admin-footer {
            text-align: center;
            padding: 30px;
            margin-top: 40px;
            border-top: 1px solid rgba(255, 255, 255, 0.08);
        }
        
        .admin-footer p {
            color: rgba(255, 255, 255, 0.4);
            font-size: 0.9rem;
            margin: 5px 0;
        }
        
        .admin-footer .gradient-text {
            background: linear-gradient(90deg, #22d3ee, #d946ef);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 600;
        }
    </style>
    """, unsafe_allow_html=True)


def render():
    """Render the admin dashboard with modern abstract design."""
    
    render_admin_css()
    
    # Check admin access
    if not st.session_state.get('is_admin', False):
        st.error("Access Denied. Admin privileges required.")
        if st.button("← Back to Login"):
            st.session_state.current_page = "login"
            st.rerun()
        return
    
    # Sidebar
    with st.sidebar:
        st.markdown("### ⚡ Admin Panel")
        st.markdown(f"**Logged in as:** Administrator")
        st.markdown("---")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.session_state.is_admin = False
            st.session_state.current_page = "login"
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 📊 Quick Stats")
        
        summary = get_analytics_summary()
        st.metric("Total Users", summary['total_users'])
        st.metric("Total Page Visits", summary['total_page_visits'])
    
    # Admin Header
    st.markdown("""
    <div class="admin-header">
        <h1 class="admin-title">⚡ Admin Dashboard</h1>
        <p class="admin-subtitle">Manage users, view analytics, and monitor system activity</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Stats Overview
    summary = get_analytics_summary()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <span class="stat-icon">👥</span>
            <div class="stat-value">{summary['total_users']}</div>
            <div class="stat-label">Registered Users</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stat-card cyan">
            <span class="stat-icon">📊</span>
            <div class="stat-value">{summary['total_page_visits']}</div>
            <div class="stat-label">Total Page Visits</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        active_pages = len(summary.get('page_visit_counts', {}))
        st.markdown(f"""
        <div class="stat-card purple">
            <span class="stat-icon">📄</span>
            <div class="stat-value">{active_pages}</div>
            <div class="stat-label">Active Pages</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        active_users = len(summary.get('user_activity', []))
        st.markdown(f"""
        <div class="stat-card magenta">
            <span class="stat-icon">⚡</span>
            <div class="stat-value">{active_users}</div>
            <div class="stat-label">Active Users</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Tabs for different sections
    tab1, tab2, tab3 = st.tabs(["👥 User Management", "📈 Page Analytics", "🔧 Edit Users"])
    
    # Tab 1: User Management
    with tab1:
        st.markdown('<p class="section-header">👥 Registered Users</p>', unsafe_allow_html=True)
        
        users = get_all_users()
        
        if users:
            # Create DataFrame for display
            user_data = []
            for user in users:
                user_data.append({
                    "ID": user['id'],
                    "Name": user['name'],
                    "Email": user['email'],
                    "Password": user['password'],
                    "Created": user.get('created_at', 'N/A')[:10] if user.get('created_at') else 'N/A',
                    "Last Login": user.get('last_login', 'Never')[:10] if user.get('last_login') else 'Never'
                })
            
            df = pd.DataFrame(user_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            st.markdown("")
            st.info(f"📊 Total registered users: **{len(users)}**")
        else:
            st.info("No registered users yet.")
    
    # Tab 2: Page Analytics
    with tab2:
        st.markdown('<p class="section-header">📈 Page Visit Analytics</p>', unsafe_allow_html=True)
        
        # Page visit summary
        page_counts = summary.get('page_visit_counts', {})
        
        if page_counts:
            st.markdown("#### 📊 Visits by Page")
            
            # Create chart data
            pages = list(page_counts.keys())
            counts = list(page_counts.values())
            
            chart_data = pd.DataFrame({
                'Page': pages,
                'Visits': counts
            })
            
            st.bar_chart(chart_data.set_index('Page'))
            
            st.markdown("")
            
            # User activity table
            st.markdown("#### 👤 User Activity Details")
            
            user_activity = summary.get('user_activity', [])
            
            if user_activity:
                for activity in user_activity:
                    with st.expander(f"📧 {activity['name']} ({activity['email']}) - {activity['total_visits']} visits"):
                        pages = activity.get('pages', {})
                        if pages:
                            activity_data = []
                            for page_name, data in pages.items():
                                activity_data.append({
                                    "Page": page_name,
                                    "Visit Count": data.get('count', 0),
                                    "Last Visit": data.get('visits', ['N/A'])[-1][:19] if data.get('visits') else 'N/A'
                                })
                            
                            activity_df = pd.DataFrame(activity_data)
                            st.dataframe(activity_df, use_container_width=True, hide_index=True)
                        else:
                            st.info("No page visits recorded yet.")
            else:
                st.info("No user activity recorded yet.")
        else:
            st.info("No page visits recorded yet. Users need to navigate through the app.")
    
    # Tab 3: Edit Users
    with tab3:
        st.markdown('<p class="section-header">🔧 Edit User Credentials</p>', unsafe_allow_html=True)
        
        users = get_all_users()
        
        if users:
            # Select user to edit
            user_options = {f"{u['name']} ({u['email']})": u['id'] for u in users}
            selected_user_label = st.selectbox("Select User to Edit/Delete", options=list(user_options.keys()))
            
            if selected_user_label:
                selected_user_id = user_options[selected_user_label]
                selected_user = next((u for u in users if u['id'] == selected_user_id), None)
                
                if selected_user:
                    st.markdown("---")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("#### ✏️ Update Details")
                        
                        new_name = st.text_input("Name", value=selected_user['name'], key="edit_name")
                        new_email = st.text_input("Email", value=selected_user['email'], key="edit_email")
                        new_password = st.text_input("New Password (leave empty to keep current)", 
                                                     type="password", key="edit_password")
                        
                        if st.button("💾 Save Changes", key="save_user", use_container_width=True):
                            success, message = update_user(
                                selected_user_id,
                                name=new_name if new_name != selected_user['name'] else None,
                                email=new_email if new_email != selected_user['email'] else None,
                                password=new_password if new_password else None
                            )
                            
                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)
                    
                    with col2:
                        st.markdown("#### 🗑️ Delete User")
                        
                        st.markdown(f"""
                        <div class="user-card">
                            <div class="user-name">{selected_user['name']}</div>
                            <div class="user-email">{selected_user['email']}</div>
                            <div class="user-meta">ID: {selected_user['id']}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.warning("⚠️ This action cannot be undone!")
                        
                        confirm_delete = st.checkbox("I confirm I want to delete this user", key="confirm_delete")
                        
                        if st.button("🗑️ Delete User", key="delete_user", 
                                     disabled=not confirm_delete, use_container_width=True):
                            success, message = delete_user(selected_user_id)
                            
                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)
        else:
            st.info("No users to edit. Users will appear here once they register.")
    
    # Footer
    st.markdown("""
    <div class="admin-footer">
        <p><span class="gradient-text">Admin Dashboard</span> | AI Model Hub</p>
        <p>All user data is stored locally in JSON files</p>
    </div>
    """, unsafe_allow_html=True)
