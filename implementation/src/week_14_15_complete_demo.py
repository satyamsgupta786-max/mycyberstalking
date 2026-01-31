import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import asyncio
import json
from datetime import datetime, timedelta

from typing import Dict, List, Optional
from typing import Dict, List, Optional
import numpy as np
import time


# Import our complete system
from week_12_13_master_orchestrator import MasterSystemOrchestrator
from database_manager import DatabaseManager

class CompleteDemoApplication:
    def __init__(self):
        self.orchestrator = MasterSystemOrchestrator()
        self.db_manager = DatabaseManager()
        self.db_manager.seed_demo_data()
        self.demo_users = self.db_manager.get_all_users()
        
    def _initialize_session_state(self):
        """Initialize authentication session state"""
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        if 'user_data' not in st.session_state:
            st.session_state.user_data = None
        if 'auth_mode' not in st.session_state:
            st.session_state.auth_mode = 'login'

    def render_login_page(self):
        """Render the login page"""
        st.markdown('<div class="main-header"><h1>🔐 System Access</h1><p>Please log in to continue</p></div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.subheader("Login")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            
            if st.button("Login", type="primary", use_container_width=True):
                user = self.db_manager.authenticate(username, password)
                if user:
                    st.session_state.authenticated = True
                    st.session_state.user_data = user
                    st.success("Login successful!")
                    st.experimental_rerun()
                else:
                    st.error("Invalid username or password")
            
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("Create Account", use_container_width=True):
                    st.session_state.auth_mode = 'signup'
                    st.experimental_rerun()
            with col_b:
                if st.button("Forgot Password?", use_container_width=True):
                    st.session_state.auth_mode = 'forgot_password'
                    st.experimental_rerun()

    def render_signup_page(self):
        """Render the signup page"""
        st.markdown('<div class="main-header"><h1>📝 Create New Account</h1><p>Join the protection network</p></div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.subheader("Register")
            new_name = st.text_input("Full Name")
            new_username = st.text_input("Username")
            new_email = st.text_input("Email")
            new_password = st.text_input("Password", type="password")
            new_profile = st.selectbox("Your Profile", ["Student", "Professional", "General User", "High-Risk Individual"])
            
            st.markdown("---")
            st.write("Security Question (for password recovery)")
            security_q = st.selectbox("Choose a Question", [
                "Your first pet name?",
                "Your mother's maiden name?",
                "The city you were born in?",
                "Your favorite childhood book?"
            ])
            security_a = st.text_input("Your Answer")
            
            if st.button("Sign Up", type="primary", use_container_width=True):
                if new_name and new_username and new_password and security_a:
                    success = self.db_manager.register_user(
                        new_username, new_password, new_email, 
                        new_name, new_profile, security_q, security_a
                    )
                    if success:
                        st.success("Account created successfully! Please log in.")
                        st.session_state.auth_mode = 'login'
                        st.experimental_rerun()
                    else:
                        st.error("Username already exists.")
                else:
                    st.warning("Please fill in all required fields.")
            
            if st.button("Back to Login", use_container_width=True):
                st.session_state.auth_mode = 'login'
                st.experimental_rerun()

    def render_forgot_password_page(self):
        """Render the forgot password page"""
        st.markdown('<div class="main-header"><h1>🔑 Password Recovery</h1><p>Reset your access</p></div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.subheader("Recover Account")
            username = st.text_input("Enter your Username")
            
            if 'recovery_step' not in st.session_state:
                st.session_state.recovery_step = 1
                
            if st.session_state.recovery_step == 1:
                if st.button("Continue", type="primary", use_container_width=True):
                    user = self.db_manager.get_user_by_username(username)
                    if user:
                        st.session_state.recovery_user = user
                        st.session_state.recovery_step = 2
                        st.experimental_rerun()
                    else:
                        st.error("Username not found")
            
            elif st.session_state.recovery_step == 2:
                user = st.session_state.recovery_user
                st.info(f"Security Question: {user['security_question']}")
                answer = st.text_input("Your Answer")
                new_pass = st.text_input("New Password", type="password")
                
                if st.button("Reset Password", type="primary", use_container_width=True):
                    success = self.db_manager.reset_password(user['username'], answer, new_pass)
                    if success:
                        st.success("Password reset successful! Please log in.")
                        del st.session_state.recovery_step
                        del st.session_state.recovery_user
                        st.session_state.auth_mode = 'login'
                        st.experimental_rerun()
                    else:
                        st.error("Incorrect security answer")
            
            if st.button("Cancel", use_container_width=True):
                if 'recovery_step' in st.session_state: del st.session_state.recovery_step
                if 'recovery_user' in st.session_state: del st.session_state.recovery_user
                st.session_state.auth_mode = 'login'
                st.experimental_rerun()

    def run_complete_demo(self):
        """Run the complete demo application"""
        
        st.set_page_config(
            page_title="AI Cyber-Stalking Prevention System",
            page_icon="🛡️",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Custom CSS
        st.markdown("""
        <style>
        .main-header {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            padding: 1.5rem;
            border-radius: 12px;
            color: white;
            text-align: center;
            margin-bottom: 2rem;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        }
        .metric-card {
            background-color: #ffffff;
            padding: 1rem;
            border-radius: 10px;
            border-left: 5px solid #667eea;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            color: #333333;
            margin-bottom: 1rem;
            transition: transform 0.2s;
            box-sizing: border-box;
            width: 100%;
            overflow: hidden;
        }
        .metric-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 8px rgba(0, 0, 0, 0.15);
        }
        .threat-high { border-left-color: #dc3545 !important; }
        .threat-medium { border-left-color: #ffc107 !important; }
        .threat-low { border-left-color: #28a745 !important; }
        </style>
        """, unsafe_allow_html=True)

        self._initialize_session_state()

        if not st.session_state.authenticated:
            if st.session_state.auth_mode == 'login':
                self.render_login_page()
            elif st.session_state.auth_mode == 'signup':
                self.render_signup_page()
            elif st.session_state.auth_mode == 'forgot_password':
                self.render_forgot_password_page()
            return
        
        # Logged in - show the dashboard
        current_user = st.session_state.user_data
        
        # Sidebar navigation
        st.sidebar.title("🛡️ Secure Panel")
        st.sidebar.write(f"Logged in as: **{current_user['name']}**")
        
        if st.sidebar.button("Logout"):
            st.session_state.authenticated = False
            st.session_state.user_data = None
            st.experimental_rerun()

        st.sidebar.divider()
        
        # Prepare navigation options based on role
        nav_options = [
            "🏠 System Dashboard",
            "🎯 Advanced Threat Detection", 
            "📱 Social Media Analysis",
            "📍 Intelligent Location Spoofing",
            "🔒 Privacy Automation",
            "📊 Analytics & Reports"
        ]
        
        is_admin = current_user.get('role') == 'admin'
        if is_admin:
            nav_options.extend([
                "👥 User Management",
                "⚙️ System Administration"
            ])
            st.sidebar.success("🔑 Admin Mode Active")
        
        # Main navigation
        demo_mode = st.sidebar.selectbox("Navigation", nav_options)
        
        selected_user_id = current_user['id']
        
        # Route to appropriate demo
        if demo_mode == "🏠 System Dashboard":
            self.show_system_dashboard(selected_user_id)
        elif demo_mode == "🎯 Advanced Threat Detection":
            self.show_advanced_threat_detection(selected_user_id)
        elif demo_mode == "📱 Social Media Analysis":
            self.show_social_media_analysis(selected_user_id)
        elif demo_mode == "📍 Intelligent Location Spoofing":
            self.show_location_spoofing(selected_user_id)
        elif demo_mode == "🔒 Privacy Automation":
            self.show_privacy_automation(selected_user_id)
        elif demo_mode == "📊 Analytics & Reports":
            self.show_analytics_reports()
        elif demo_mode == "👥 User Management":
            self.show_user_management()
        elif demo_mode == "⚙️ System Administration":
            self.show_system_administration()
    
    def show_system_dashboard(self, user_id: str):
        """Show comprehensive system dashboard"""
        
        st.header("🏠 System Dashboard")
        
        # Get user dashboard data
        try:
            # Use get_dashboard_summary directly and synchronously
            dashboard_data = self.orchestrator.get_dashboard_summary(user_id)
        except Exception as e:
            st.error(f"Connection error: {e}")
            dashboard_data = self._get_mock_dashboard_data(user_id)
        
        # Top metrics row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            threat_level = dashboard_data.get('current_protection_level', 'NORMAL')
            threat_color = {'LOW': 'green', 'MEDIUM': 'orange', 'HIGH': 'red', 'CRITICAL': 'red'}
            st.metric(
                "🎯 Threat Level", 
                threat_level,
                delta="Real-time",
                delta_color="off"
            )
        
        with col2:
            privacy_score = dashboard_data.get('privacy_score', 0.75)
            st.metric(
                "🔒 Privacy Score",
                f"{privacy_score:.0%}",
                delta=f"{'+5%' if privacy_score > 0.7 else '-3%'}",
                delta_color="normal"
            )
        
        with col3:
            active_protections = len(dashboard_data.get('active_protections', {}))
            st.metric(
                "🛡️ Active Protections",
                active_protections,
                delta="Auto-managed"
            )
        
        with col4:
            st.metric(
                "📊 System Status",
                "OPERATIONAL",
                delta="99.9% uptime"
            )
        
        # Main dashboard content
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("📈 Threat Analysis Timeline")
            
            # Generate sample threat timeline
            dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
            threat_scores = np.random.beta(2, 5, 30)  # Realistic threat distribution
            
            df_threats = pd.DataFrame({
                'Date': dates,
                'Threat Score': threat_scores,
                'Threat Level': ['HIGH' if x > 0.7 else 'MEDIUM' if x > 0.4 else 'LOW' for x in threat_scores]
            })
            
            fig = px.line(df_threats, x='Date', y='Threat Score', 
                         color='Threat Level', title="30-Day Threat Analysis")
            fig.add_hline(y=0.7, line_dash="dash", line_color="red", 
                         annotation_text="High Risk Threshold")
            fig.add_hline(y=0.4, line_dash="dash", line_color="orange",
                         annotation_text="Medium Risk Threshold")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("🔔 Recent Activities")
            
            # Use real activities if available, otherwise mock
            activities = dashboard_data.get('recent_actions', [])
            if not activities or not isinstance(activities, list):
                # Fallback to mock if structure is different
                activities = [
                    {"time": "2 min ago", "action": "Location spoofed", "status": "✅"},
                    {"time": "15 min ago", "action": "High-risk post blocked", "status": "🚨"},
                    {"time": "1 hour ago", "action": "Privacy settings adjusted", "status": "🔒"},
                ]
            
            import html
            for activity in activities:
                # Sanitize inputs
                action_text = html.escape(str(activity.get('action', 'Unknown')))
                status_icon = html.escape(str(activity.get('status', 'ℹ️')))
                time_text = html.escape(str(activity.get('time', 'Just now')))
                
                # Handle different structure from orchestrator (PrivacyAutomationController uses 'description')
                if 'description' in activity:
                     action_text = html.escape(str(activity['description']))
                     status_icon = "ℹ️"
                     time_text = html.escape(str(activity.get('timestamp', 'Just now')))

                st.markdown(f"""
                <div style="padding: 0.5rem; margin: 0.5rem 0; background: #f8f9fa; border-radius: 5px;">
                    <strong>{status_icon} {action_text}</strong><br>
                    <small style="color: #666;">{time_text}</small>
                </div>
                """, unsafe_allow_html=True)
        
        # Protection status
        st.subheader("🛡️ Active Protection Systems")
        
        protection_cols = st.columns(4)
        protections = [
            {"name": "Location Spoofing", "status": True, "effectiveness": 0.92},
            {"name": "Social Media Monitoring", "status": True, "effectiveness": 0.88},
            {"name": "Privacy Automation", "status": True, "effectiveness": 0.95},
            {"name": "Emergency Alerts", "status": False, "effectiveness": 0.0}
        ]
        
        for i, protection in enumerate(protections):
            with protection_cols[i]:
                status_icon = "🟢" if protection["status"] else "🔴"
                effectiveness = f"{protection['effectiveness']:.0%}" if protection["status"] else "Inactive"
                
                # Dynamic styling based on status
                border_color = "#28a745" if protection["status"] else "#dc3545"
                bg_color = "#f0fff4" if protection["status"] else "#fff5f5"
                
                st.markdown(f"""
                <div class="metric-card" style="border-left-color: {border_color}; background-color: {bg_color};">
                    <h4 style="margin: 0; color: #1f2937;">{status_icon} {protection['name']}</h4>
                    <p style="margin: 5px 0 0 0; color: #4b5563;">Effectiveness: <strong style="color: {border_color};">{effectiveness}</strong></p>
                </div>
                """, unsafe_allow_html=True)
    
    def show_advanced_threat_detection(self, user_id: str):
        """Show advanced threat detection interface"""
        
        st.header("🎯 Advanced AI Threat Detection")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("📊 Behavioral Analysis Input")
            
            # Advanced input controls
            location_requests = st.slider("Location Access Requests (24h)", 0, 100, 15)
            
            access_times = st.multiselect(
                "Unusual Access Times",
                ["00:30", "01:15", "02:45", "03:20", "04:10", "23:45"],
                default=["02:45", "03:20"]
            )
            
            permission_changes = st.slider("App Permission Changes", 0, 20, 3)
            social_posts = st.slider("Social Posts with Location", 0, 50, 8)
            sharing_enabled = st.slider("Location Sharing Apps", 0, 15, 5)
            
            # Advanced behavioral indicators
            st.subheader("🧠 Advanced Behavioral Indicators")
            
            device_changes = st.slider("Device/Network Changes", 0, 10, 2)
            app_usage_variance = st.slider("App Usage Pattern Variance", 0.0, 1.0, 0.3)
            weekend_activity = st.slider("Weekend Activity Level", 0, 10, 4)
            
            if st.button("🔍 Run Advanced Threat Analysis", type="primary"):
                
                # Prepare comprehensive data
                activity_data = {
                    'location_requests': location_requests,
                    'access_times': access_times,
                    'permission_changes': permission_changes,
                    'social_posts': social_posts,
                    'sharing_enabled': sharing_enabled / 10,
                    'device_changes': device_changes,
                    'app_usage': {'variance': app_usage_variance},
                    'weekend_activity': weekend_activity,
                    'recent_locations': [
                        {'lat': 40.7589, 'lng': -73.9851},
                        {'lat': 40.7591, 'lng': -73.9849}
                    ]
                }
                
                # Run analysis
                try:
                    result = asyncio.run(
                        self.orchestrator.process_user_activity(user_id, activity_data)
                    )
                    st.session_state.threat_analysis = result
                except:
                    # Fallback to direct threat detection
                    result = self.orchestrator.threat_detector.predict_threat_level(activity_data)
                    st.session_state.threat_analysis = {'threat_analysis': result}
        
        with col2:
            st.subheader("🤖 AI Analysis Results")
            
            if 'threat_analysis' in st.session_state:
                analysis = st.session_state.threat_analysis
                threat_data = analysis.get('threat_analysis', analysis)
                
                # Risk gauge
                risk_score = threat_data.get('risk_score', 0.5)
                
                fig = go.Figure(go.Indicator(
                    mode="gauge+number+delta",
                    value=risk_score,
                    domain={'x': [0, 1], 'y': [0, 1]},
                    title={'text': "AI Threat Risk Score"},
                    delta={'reference': 0.5},
                    gauge={
                        'axis': {'range': [None, 1]},
                        'bar': {'color': "darkblue"},
                        'steps': [
                            {'range': [0, 0.3], 'color': "lightgreen"},
                            {'range': [0.3, 0.7], 'color': "yellow"},
                            {'range': [0.7, 1], 'color': "red"}
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': 0.7
                        }
                    }
                ))
                st.plotly_chart(fig, use_container_width=True)
                
                # Threat level and confidence
                threat_level = threat_data.get('threat_level', 'MEDIUM')
                confidence = threat_data.get('confidence', 0.8)
                
                threat_colors = {'LOW': 'green', 'MEDIUM': 'orange', 'HIGH': 'red', 'CRITICAL': 'red'}
                
                st.markdown(f"""
                <div style="text-align: center; padding: 1rem;">
                    <h2 style="color: {threat_colors.get(threat_level, 'gray')};">
                        🎯 Threat Level: {threat_level}
                    </h2>
                    <p>Confidence: {confidence:.0%}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Feature analysis
                if 'feature_analysis' in threat_data:
                    st.subheader("📊 Risk Factor Breakdown")
                    
                    for factor in threat_data['feature_analysis'][:5]:  # Top 5 factors
                        factor_name = factor['factor']
                        factor_value = factor['value']
                        risk_level = factor['risk_level']
                        
                        color = {'HIGH': 'red', 'MEDIUM': 'orange', 'LOW': 'green'}.get(risk_level, 'gray')
                        
                        st.markdown(f"""
                        <div class="metric-card" style="border-left-color: {color}; margin-bottom: 0.8rem; padding: 0.8rem;">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                                <strong style="color: #333; font-size: 1.05rem;">{factor_name.replace('_', ' ').title()}</strong>
                                <span style="background-color: {color}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem; font-weight: bold;">{risk_level}</span>
                            </div>
                            <div style="background: #e9ecef; border-radius: 4px; height: 8px; margin: 8px 0;">
                                <div style="background: {color}; height: 100%; width: {min(factor_value*100, 100):.0f}%; border-radius: 4px; transition: width 0.5s;"></div>
                            </div>
                            <div style="text-align: right;">
                                <small style="color: #666; font-family: monospace;">Contribution: {factor_value:.2f}</small>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                
                # AI Recommendations
                st.subheader("🤖 AI Recommendations")
                recommendations = threat_data.get('recommendations', [])
                
                for i, rec in enumerate(recommendations):
                    st.markdown(f"**{i+1}.** {rec}")
    
    def show_social_media_analysis(self, user_id: str):
        """Show social media analysis interface"""
        
        st.header("📱 Advanced Social Media Analysis")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("📝 Content Analysis")
            
            # Sample posts with different risk levels
            sample_posts = {
                "Low Risk": "Just finished studying at the library! Great day for learning 📚",
                "Medium Risk": "At Central Coffee Shop on 5th Street, come join me for study group!",
                "High Risk": "Home alone all weekend, parents are out of town. Address is 123 Main St, room 4B",
                "Critical Risk": "Feeling so lonely and depressed. I'm always alone at home after 10pm. My routine never changes - same place, same time every day. Call me at 555-0123"
            }
            
            selected_risk_level = st.selectbox("Select Sample Post Risk Level", list(sample_posts.keys()))
            
            post_content = st.text_area(
                "Social Media Post Content",
                value=sample_posts[selected_risk_level],
                height=150,
                help="Edit the content or use the sample posts to see different risk levels"
            )
            
            # Analysis options
            st.subheader("🔧 Analysis Options")
            
            include_entities = st.checkbox("Include Named Entity Recognition", value=True)
            include_sentiment = st.checkbox("Include Sentiment Analysis", value=True)
            include_context = st.checkbox("Include Context Analysis", value=True)
            
            if st.button("🔍 Analyze Post Content", type="primary"):
                
                # Run comprehensive analysis
                try:
                    analysis = self.orchestrator.social_analyzer.analyze_post_comprehensive(
                        post_content, {'include_entities': include_entities}
                    )
                    st.session_state.social_analysis = analysis
                except Exception as e:
                    st.error(f"Analysis error: {e}")
        
        with col2:
            st.subheader("🤖 AI Analysis Results")
            
            if 'social_analysis' in st.session_state:
                analysis = st.session_state.social_analysis
                
                # Risk score display
                risk_score = analysis.get('risk_score', 0.0)
                
                # Color-coded risk level
                if risk_score > 0.8:
                    risk_color = "red" 
                    risk_level = "CRITICAL"
                elif risk_score > 0.6:
                    risk_color = "orange" 
                    risk_level = "HIGH"
                elif risk_score > 0.3:
                    risk_color = "yellow"
                    risk_level = "MEDIUM"
                else:
                    risk_color = "green"
                    risk_level = "LOW"
                
                st.markdown(f"""
                <div style="text-align: center; padding: 1rem; background: {risk_color}20; border-radius: 10px; margin: 1rem 0;">
                    <h2 style="color: {risk_color};">Privacy Risk Score: {risk_score:.2f}</h2>
                    <h3>Risk Level: {risk_level}</h3>
                </div>
                """, unsafe_allow_html=True)
                
                # Detected locations
                if analysis.get('detected_locations'):
                    st.subheader("🌍 Detected Locations")
                    for i, location in enumerate(analysis['detected_locations']):
                        st.markdown(f"**{i+1}.** {location.get('text', location)} - *{location.get('pattern_type', 'location')}*")
                
                # Time indicators
                if analysis.get('time_indicators'):
                    st.subheader("⏰ Time Information Detected")
                    for i, time_info in enumerate(analysis['time_indicators']):
                        st.markdown(f"**{i+1}.** {time_info.get('text', time_info)} - Risk: {time_info.get('risk_level', 'MEDIUM')}")
                
                # Privacy risks by category
                if analysis.get('privacy_risks'):
                    st.subheader("⚠️ Privacy Risk Categories")
                    
                    for category, risk_data in analysis['privacy_risks'].items():
                        if risk_data.get('keyword_count', 0) > 0:
                            st.markdown(f"**{category.replace('_', ' ').title()}:** {risk_data['keyword_count']} issues found")
                            for keyword in risk_data.get('found_keywords', []):
                                st.markdown(f"  • {keyword}")
                
                # Sentiment analysis
                if 'sentiment_analysis' in analysis:
                    sentiment = analysis['sentiment_analysis']
                    st.subheader("😊 Sentiment Analysis")
                    
                    col_pol, col_sub, col_vuln = st.columns(3)
                    
                    with col_pol:
                        polarity = sentiment.get('polarity', 0)
                        st.metric("Polarity", f"{polarity:.2f}", help="Positive/Negative sentiment")
                    
                    with col_sub:
                        subjectivity = sentiment.get('subjectivity', 0)
                        st.metric("Subjectivity", f"{subjectivity:.2f}", help="Objective/Subjective content")
                    
                    with col_vuln:
                        vulnerability = sentiment.get('vulnerability_score', 0)
                        st.metric("Vulnerability", f"{vulnerability:.2f}", help="Emotional vulnerability indicator")
                
                # Recommendations
                st.subheader("💡 AI Recommendations")
                recommendations = analysis.get('recommendations', [])
                
                if recommendations:
                    for i, rec in enumerate(recommendations):
                        st.markdown(f"**{i+1}.** {rec}")
                else:
                    st.success("✅ No privacy concerns detected in this content!")
    
    def show_location_spoofing(self, user_id: str):
        """Show intelligent location spoofing interface"""
        
        st.header("📍 Intelligent Location Spoofing")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("📍 Location Input")
            
            # Real location input
            real_lat = st.number_input("Real Latitude", value=40.7589, format="%.6f")
            real_lng = st.number_input("Real Longitude", value=-73.9851, format="%.6f")
            
            # Context inputs
            st.subheader("🎯 Context Information")
            
            threat_level = st.selectbox("Current Threat Level", ["LOW", "MEDIUM", "HIGH", "CRITICAL"])
            activity_context = st.selectbox("Current Activity", 
                ["study", "eat", "exercise", "social", "work", "general"])
            
            time_context = st.selectbox("Time Context",
                ["Morning Classes", "Lunch Break", "Afternoon Study", "Evening Activities", "Late Night"])
            
            # Advanced options
            st.subheader("⚙️ Advanced Options")
            
            spoofing_strategy = st.selectbox("Spoofing Strategy", 
                ["conservative", "moderate", "aggressive", "extreme"])
            
            generate_trail = st.checkbox("Generate Location Trail", value=False)
            trail_duration = st.slider("Trail Duration (hours)", 1, 12, 4) if generate_trail else 0
            
            if st.button("🎯 Generate Intelligent Location", type="primary"):
                
                real_location = {'lat': real_lat, 'lng': real_lng}
                context = {
                    'threat_level': threat_level,
                    'activity': activity_context,
                    'time_context': time_context,
                    'strategy': spoofing_strategy
                }
                
                try:
                    if generate_trail:
                        # Generate location trail
                        trail = self.orchestrator.location_spoofer.create_location_trail(
                            user_id, real_location, trail_duration, context
                        )
                        st.session_state.location_trail = trail
                        st.session_state.single_location = trail[0] if trail else None
                    else:
                        # Generate single location
                        fake_location = self.orchestrator.location_spoofer.generate_intelligent_location(
                            user_id, real_location, context
                        )
                        st.session_state.single_location = fake_location
                        st.session_state.location_trail = None
                    
                    st.session_state.real_location = real_location
                    
                except Exception as e:
                    st.error(f"Location generation error: {e}")
        
        with col2:
            st.subheader("🗺️ Generated Locations")
            
            if 'single_location' in st.session_state and st.session_state.single_location:
                
                # Display single location or first location from trail
                fake_location = st.session_state.single_location
                real_location = st.session_state.real_location
                
                # Create map data
                map_data = pd.DataFrame([
                    {
                        'lat': real_location['lat'],
                        'lon': real_location['lng'],
                        'type': 'Real Location',
                        'size': 15,
                        'color': 'red'
                    },
                    {
                        'lat': fake_location['lat'],
                        'lon': fake_location['lng'], 
                        'type': f"Fake Location ({fake_location.get('name', 'Generated')})",
                        'size': 12,
                        'color': 'blue'
                    }
                ])
                
                # Add trail locations if available
                if 'location_trail' in st.session_state and st.session_state.location_trail:
                    trail_data = []
                    for i, loc in enumerate(st.session_state.location_trail[1:6]):  # Show first 5 trail points
                        trail_data.append({
                            'lat': loc['lat'],
                            'lon': loc['lng'],
                            'type': f"Trail Point {i+1}",
                            'size': 8,
                            'color': 'green'
                        })
                    
                    trail_df = pd.DataFrame(trail_data)
                    map_data = pd.concat([map_data, trail_df], ignore_index=True)
                
                # Create interactive map
                fig = px.scatter_mapbox(
                    map_data,
                    lat="lat",
                    lon="lon",
                    color="type",
                    size="size",
                    hover_name="type",
                    zoom=14,
                    height=400,
                    title="Real vs Spoofed Locations"
                )
                fig.update_layout(mapbox_style="open-street-map")
                st.plotly_chart(fig, use_container_width=True)
                
                # Location details
                st.subheader("📊 Location Analysis")
                
                col_real, col_fake = st.columns(2)
                
                with col_real:
                    st.markdown("**🔴 Real Location**")
                    st.write(f"Lat: {real_location['lat']:.6f}")
                    st.write(f"Lng: {real_location['lng']:.6f}")
                
                with col_fake:
                    st.markdown("**🔵 Spoofed Location**")
                    st.write(f"Lat: {fake_location['lat']:.6f}")
                    st.write(f"Lng: {fake_location['lng']:.6f}")
                    st.write(f"Name: {fake_location.get('name', 'Generated')}")
                    st.write(f"Category: {fake_location.get('category', 'Unknown')}")
                
                # Spoofing effectiveness
                believability = fake_location.get('believability_score', 0.8)
                confidence = fake_location.get('spoofing_confidence', 0.85)
                
                st.subheader("🎯 Spoofing Effectiveness")
                
                col_bel, col_conf = st.columns(2)
                
                with col_bel:
                    st.metric("Believability Score", f"{believability:.0%}")
                
                with col_conf:
                    st.metric("Generation Confidence", f"{confidence:.0%}")
                
                # Distance analysis
                from geopy.distance import geodesic
                distance = geodesic(
                    (real_location['lat'], real_location['lng']),
                    (fake_location['lat'], fake_location['lng'])
                ).kilometers
                
                st.metric("Distance from Real", f"{distance:.2f} km")
                
                # Trail analysis if available
                if 'location_trail' in st.session_state and st.session_state.location_trail:
                    st.subheader("🛤️ Location Trail Analysis")
                    
                    trail = st.session_state.location_trail
                    st.write(f"**Trail Length:** {len(trail)} locations over {trail_duration} hours")
                    
                    # Show trail effectiveness
                    avg_believability = np.mean([loc.get('believability_score', 0.8) for loc in trail])
                    st.metric("Average Trail Believability", f"{avg_believability:.0%}")


    def show_privacy_automation(self, user_id: str):
        """Show privacy automation interface"""
        
        st.header("🔒 Advanced Privacy Automation")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("⚙️ Automation Settings")
            
            # Current automation status
            try:
                privacy_status = self.orchestrator.privacy_controller.get_user_privacy_status(user_id)
            except:
                privacy_status = self._get_mock_privacy_status(user_id)
            
            current_mode = privacy_status.get('current_privacy_mode', 'NORMAL')
            privacy_score = privacy_status.get('privacy_score', 0.75)
            
            st.markdown(f"""
            <div style="padding: 1rem; background: #f8f9fa; border-radius: 10px; margin: 1rem 0;">
                <h3>Current Privacy Mode: <span style="color: #667eea;">{current_mode}</span></h3>
                <h4>Privacy Score: {privacy_score:.0%}</h4>
            </div>
            """, unsafe_allow_html=True)
            
            # Manual override controls
            st.subheader("🎛️ Manual Override Controls")
            
            override_location_sharing = st.checkbox("Disable Location Sharing", value=True)
            override_social_visibility = st.selectbox("Social Media Visibility", 
                ["public", "friends", "private"], index=2)
            override_app_permissions = st.selectbox("App Permissions Level",
                ["normal", "restricted", "minimal"], index=1)
            override_location_spoofing = st.checkbox("Enable Location Spoofing", value=True)
            override_emergency_mode = st.checkbox("Emergency Mode", value=False)
            
            if st.button("🔧 Apply Manual Overrides", type="primary"):
                
                override_settings = {
                    'location_sharing': not override_location_sharing,
                    'social_media_visibility': override_social_visibility,
                    'app_permissions': override_app_permissions,
                    'location_spoofing': override_location_spoofing,
                    'emergency_mode': override_emergency_mode
                }
                
                try:
                    result = asyncio.run(
                        self.orchestrator.privacy_controller.manual_privacy_override(
                            user_id, override_settings
                        )
                    )
                    st.session_state.privacy_override_result = result
                    st.success("✅ Privacy settings updated successfully!")
                except Exception as e:
                    st.error(f"Override failed: {e}")
            
            # Emergency shutdown
            st.subheader("🚨 Emergency Controls")
            
            if st.button("🚨 EMERGENCY SHUTDOWN", type="primary", 
                        help="Activate maximum privacy protection immediately"):
                try:
                    result = asyncio.run(self.orchestrator.emergency_shutdown(user_id))
                    st.session_state.emergency_result = result
                    st.error("🚨 EMERGENCY MODE ACTIVATED - All privacy protections enabled!")
                except Exception as e:
                    st.error(f"Emergency activation failed: {e}")
        
        with col2:
            st.subheader("📊 Privacy Protection Status")
            
            # Active protections display
            active_protections = privacy_status.get('active_protections', {})
            
            protection_items = [
                {"name": "Location Spoofing", "key": "location_spoofing", "icon": "📍"},
                {"name": "Content Filtering", "key": "content_filtering", "icon": "📱"},
                {"name": "Network Protection", "key": "network_protection", "icon": "🌐"},
                {"name": "Behavioral Monitoring", "key": "behavioral_monitoring", "icon": "👁️"},
                {"name": "Emergency Alerts", "key": "emergency_alerts", "icon": "🚨"}
            ]
            
            for protection in protection_items:
                is_active = active_protections.get(protection["key"], False)
                status_color = "green" if is_active else "red"
                status_text = "ACTIVE" if is_active else "INACTIVE"
                
                st.markdown(f"""
                <div style="padding: 0.8rem; margin: 0.5rem 0; background: #f8f9fa; border-radius: 8px; 
                           border-left: 4px solid {status_color};">
                    <h4>{protection["icon"]} {protection["name"]}</h4>
                    <p style="color: {status_color}; font-weight: bold;">{status_text}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Privacy score breakdown
            st.subheader("📈 Privacy Score Breakdown")
            
            score_components = {
                "Location Protection": 0.85,
                "Social Media Privacy": 0.70,
                "App Permissions": 0.90,
                "Network Security": 0.65,
                "Emergency Readiness": 0.80
            }
            
            for component, score in score_components.items():
                st.markdown(f"""
                <div style="margin: 0.5rem 0;">
                    <strong>{component}</strong>
                    <div style="background: #e9ecef; border-radius: 10px; height: 20px; margin: 5px 0;">
                        <div style="background: #667eea; height: 100%; width: {score*100:.0f}%; 
                                   border-radius: 10px; text-align: center; line-height: 20px; color: white; font-size: 12px;">
                            {score:.0%}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            # Recent privacy actions
            st.subheader("📋 Recent Privacy Actions")
            
            recent_actions = [
                {"time": "5 min ago", "action": "Location sharing disabled", "type": "auto"},
                {"time": "20 min ago", "action": "Social media set to private", "type": "auto"},
                {"time": "1 hour ago", "action": "App permissions restricted", "type": "manual"},
                {"time": "3 hours ago", "action": "VPN auto-connect enabled", "type": "auto"}
            ]
            
            for action in recent_actions:
                action_color = "#667eea" if action["type"] == "auto" else "#28a745"
                action_icon = "🤖" if action["type"] == "auto" else "👤"
                
                st.markdown(f"""
                <div style="padding: 0.5rem; margin: 0.3rem 0; background: #f8f9fa; border-radius: 5px;
                           border-left: 3px solid {action_color};">
                    <strong>{action_icon} {action['action']}</strong><br>
                    <small style="color: #666;">{action['time']} - {action['type'].title()}</small>
                </div>
                """, unsafe_allow_html=True)
    
    def show_analytics_reports(self):
        """Show comprehensive analytics and reports"""
        
        st.header("📊 Analytics & Reports")
        
        # System overview metrics
        try:
            system_status = self.orchestrator.get_system_status()
            automation_stats = self.orchestrator.privacy_controller.get_automation_statistics()
        except:
            system_status = self._get_mock_system_status()
            automation_stats = self._get_mock_automation_stats()
        
        # Top-level metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("👥 Protected Users", automation_stats.get('total_users_protected', 156))
        
        with col2:
            st.metric("🎯 Threats Processed", automation_stats.get('total_threats_processed', 2847))
        
        with col3:
            st.metric("⏱️ Avg Response Time", f"{system_status.get('performance_metrics', {}).get('average_response_time', 0.85):.2f}s")
        
        with col4:
            st.metric("📈 System Uptime", f"{system_status.get('uptime_hours', 720):.0f}h")
        
        # Threat analysis charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎯 Threat Level Distribution")
            
            threat_dist = automation_stats.get('threat_level_distribution', {
                'LOW': 1245, 'MEDIUM': 892, 'HIGH': 456, 'CRITICAL': 89
            })
            
            fig = px.pie(
                values=list(threat_dist.values()),
                names=list(threat_dist.keys()),
                title="Threat Levels (Last 30 Days)",
                color_discrete_map={
                    'LOW': '#28a745',
                    'MEDIUM': '#ffc107', 
                    'HIGH': '#fd7e14',
                    'CRITICAL': '#dc3545'
                }
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("📈 Protection Effectiveness")
            
            # Generate effectiveness data
            dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
            effectiveness = np.random.beta(8, 2, 30) * 100  # High effectiveness distribution
            
            df_effectiveness = pd.DataFrame({
                'Date': dates,
                'Effectiveness %': effectiveness
            })
            
            fig = px.line(df_effectiveness, x='Date', y='Effectiveness %',
                         title="AI Protection Effectiveness Over Time")
            fig.add_hline(y=90, line_dash="dash", line_color="green",
                         annotation_text="Target: 90%")
            st.plotly_chart(fig, use_container_width=True)
        
        # Detailed analytics
        st.subheader("📋 Detailed System Analytics")
        
        tab1, tab2, tab3, tab4 = st.tabs(["🎯 Threat Analysis", "📱 Social Media", "📍 Location", "🔒 Privacy"])
        
        with tab1:
            st.subheader("Threat Detection Analytics")
            
            # Feature importance analysis
            feature_importance = {
                'Location Access Patterns': 0.25,
                'Unusual Time Activity': 0.20,
                'Social Media Behavior': 0.18,
                'App Permission Changes': 0.15,
                'Device/Network Changes': 0.12,
                'Privacy Setting Modifications': 0.10
            }
            
            fig = px.bar(
                x=list(feature_importance.values()),
                y=list(feature_importance.keys()),
                orientation='h',
                title="AI Model Feature Importance",
                labels={'x': 'Importance Score', 'y': 'Features'}
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Threat timeline
            st.subheader("📈 Threat Detection Timeline")
            
            # Generate realistic threat timeline
            hours = list(range(24))
            threat_counts = [
                5, 3, 8, 12, 6, 4, 15, 25, 35, 28, 22, 30,
                45, 38, 42, 55, 48, 52, 35, 28, 22, 18, 12, 8
            ]
            
            df_timeline = pd.DataFrame({
                'Hour': hours,
                'Threat Count': threat_counts
            })
            
            fig = px.bar(df_timeline, x='Hour', y='Threat Count',
                        title="Threat Detection by Hour of Day")
            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            st.subheader("Social Media Analysis")
            
            # Risk category breakdown
            risk_categories = {
                'Location Specific': 342,
                'Vulnerability Indicators': 198,
                'Routine Patterns': 156,
                'Emotional Vulnerability': 89,
                'Personal Information': 67
            }
            
            fig = px.bar(
                x=list(risk_categories.keys()),
                y=list(risk_categories.values()),
                title="Social Media Risk Categories (Last 30 Days)"
            )
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
            
            # Platform analysis
            platform_data = {
                'Platform': ['Instagram', 'TikTok', 'Twitter', 'Facebook', 'Snapchat'],
                'Posts Analyzed': [1245, 892, 756, 543, 321],
                'High Risk Posts': [89, 156, 67, 34, 78],
                'Risk Rate %': [7.1, 17.5, 8.9, 6.3, 24.3]
            }
            
            df_platforms = pd.DataFrame(platform_data)
            
            fig = px.scatter(df_platforms, x='Posts Analyzed', y='High Risk Posts',
                           size='Risk Rate %', hover_name='Platform',
                           title="Platform Risk Analysis")
            st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            st.subheader("Location Spoofing Analytics")
            
            # Spoofing effectiveness by strategy
            strategy_effectiveness = {
                'Conservative': 0.92,
                'Moderate': 0.87,
                'Aggressive': 0.78,
                'Extreme': 0.65
            }
            
            fig = px.bar(
                x=list(strategy_effectiveness.keys()),
                y=list(strategy_effectiveness.values()),
                title="Spoofing Strategy Effectiveness",
                labels={'y': 'Believability Score'}
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Location category usage
            location_usage = {
                'Academic': 45,
                'Dining': 28,
                'Recreation': 15,
                'Services': 8,
                'Residential': 4
            }
            
            fig = px.pie(
                values=list(location_usage.values()),
                names=list(location_usage.keys()),
                title="Spoofed Location Categories (%)"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with tab4:
            st.subheader("Privacy Automation Analytics")
            
            # Privacy score distribution
            privacy_scores = np.random.beta(3, 1, 1000) * 100  # Skewed towards higher scores
            
            fig = px.histogram(
                x=privacy_scores,
                nbins=20,
                title="User Privacy Score Distribution",
                labels={'x': 'Privacy Score (%)', 'y': 'Number of Users'}
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Automation actions over time
            dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
            actions_data = {
                'Date': dates,
                'Privacy Adjustments': np.random.poisson(25, 30),
                'Location Spoofing': np.random.poisson(18, 30),
                'Emergency Activations': np.random.poisson(2, 30)
            }
            
            df_actions = pd.DataFrame(actions_data)
            
            fig = px.line(df_actions, x='Date', 
                         y=['Privacy Adjustments', 'Location Spoofing', 'Emergency Activations'],
                         title="Automated Protection Actions Over Time")
            st.plotly_chart(fig, use_container_width=True)
    
    def show_system_administration(self):
        """Show system administration interface"""
        
        st.header("⚙️ System Administration")
        
        # System status overview
        try:
            system_status = self.orchestrator.get_system_status()
        except:
            system_status = self._get_mock_system_status()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("🖥️ System Health Dashboard")
            
            # Component status
            components = system_status.get('ai_components_status', {})
            
            for component, status in components.items():
                status_color = "green" if status == "OPERATIONAL" else "red"
                status_icon = "🟢" if status == "OPERATIONAL" else "🔴"
                
                st.markdown(f"""
                <div style="padding: 1rem; margin: 0.5rem 0; background: #f8f9fa; border-radius: 8px;
                           border-left: 4px solid {status_color};">
                    <h4>{status_icon} {component.replace('_', ' ').title()}</h4>
                    <p style="color: {status_color}; font-weight: bold;">Status: {status}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Performance metrics
            st.subheader("📊 Performance Metrics")
            
            metrics = system_status.get('performance_metrics', {})
            
            perf_col1, perf_col2, perf_col3 = st.columns(3)
            
            with perf_col1:
                st.metric("Avg Response Time", f"{metrics.get('average_response_time', 0.85):.2f}s")
            
            with perf_col2:
                st.metric("Total Requests", f"{metrics.get('total_threats_detected', 2847):,}")
            
            with perf_col3:
                st.metric("Success Rate", "99.7%")
        
        with col2:
            st.subheader("🔧 Admin Controls")
            
            # System controls
            if st.button("🔄 Restart AI Components"):
                st.info("🔄 Restarting AI components...")
                # Simulate restart
                import time
                time.sleep(2)
                st.success("✅ AI components restarted successfully!")
            
            if st.button("💾 Backup System Data"):
                st.info("💾 Creating system backup...")
                time.sleep(1)
                st.success("✅ System backup completed!")
            
            if st.button("🧹 Clear Cache"):
                st.info("🧹 Clearing system cache...")
                time.sleep(1)
                st.success("✅ Cache cleared!")
            
            if st.button("📊 Generate Report"):
                st.info("📊 Generating comprehensive report...")
                time.sleep(2)
                st.success("✅ Report generated and saved!")
        
        # Configuration management
        st.subheader("⚙️ Configuration Management")
        
        config_tab1, config_tab2, config_tab3 = st.tabs(["🎯 AI Models", "🔒 Security", "📊 Monitoring"])
        
        with config_tab1:
            st.subheader("AI Model Configuration")
            
            # Threat detection settings
            st.write("**Threat Detection Model**")
            contamination_rate = st.slider("Anomaly Detection Contamination Rate", 0.05, 0.2, 0.1)
            confidence_threshold = st.slider("Confidence Threshold", 0.5, 0.95, 0.8)
            
            # Social media analysis settings
            st.write("**Social Media Analysis**")
            risk_threshold = st.slider("Risk Score Threshold", 0.3, 0.8, 0.5)
            enable_entity_recognition = st.checkbox("Enable Named Entity Recognition", value=True)
            
            # Location spoofing settings
            st.write("**Location Spoofing**")
            default_strategy = st.selectbox("Default Spoofing Strategy", 
                ["conservative", "moderate", "aggressive"], index=1)
            believability_threshold = st.slider("Believability Threshold", 0.4, 0.9, 0.7)
            
            if st.button("💾 Save AI Configuration"):
                st.success("✅ AI model configuration saved!")
        
        with config_tab2:
            st.subheader("Security Configuration")
            
            # Authentication settings
            st.write("**Authentication**")
            enable_2fa = st.checkbox("Enable Two-Factor Authentication", value=True)
            session_timeout = st.slider("Session Timeout (minutes)", 15, 120, 30)
            
            # Privacy settings
            st.write("**Privacy & Data Protection**")
            data_retention_days = st.slider("Data Retention Period (days)", 7, 90, 30)
            enable_encryption = st.checkbox("Enable End-to-End Encryption", value=True)
            
            # Emergency settings
            st.write("**Emergency Response**")
            auto_emergency_threshold = st.slider("Auto Emergency Activation Threshold", 0.8, 1.0, 0.9)
            emergency_contact_delay = st.slider("Emergency Contact Delay (seconds)", 0, 300, 60)
            
            if st.button("🔒 Save Security Configuration"):
                st.success("✅ Security configuration saved!")
        
        with config_tab3:
            st.subheader("Monitoring Configuration")
            
            # Logging settings
            st.write("**Logging**")
            log_level = st.selectbox("Log Level", ["DEBUG", "INFO", "WARNING", "ERROR"], index=1)
            enable_detailed_logging = st.checkbox("Enable Detailed Logging", value=True)
            
            # Alerting settings
            st.write("**Alerting**")
            enable_email_alerts = st.checkbox("Enable Email Alerts", value=True)
            alert_threshold = st.slider("Alert Threshold (threat level)", 0.6, 1.0, 0.8)
            
            # Performance monitoring
            st.write("**Performance Monitoring**")
            enable_performance_tracking = st.checkbox("Enable Performance Tracking", value=True)
            metrics_retention_days = st.slider("Metrics Retention (days)", 30, 365, 90)
            
            if st.button("📊 Save Monitoring Configuration"):
                st.success("✅ Monitoring configuration saved!")

    def show_user_management(self):
        """Show user management interface"""
        st.header("👥 User Management")
        
        # Display all users in a table
        st.subheader("📋 Registered Users")
        users = self.db_manager.get_all_users()
        if users:
            # Convert to list of dicts for DataFrame
            user_list = []
            for uid, udata in users.items():
                user_list.append({
                    'ID': uid,
                    'Username': udata.get('username', 'N/A'),
                    'Name': udata.get('name', 'N/A'),
                    'Email': udata.get('email', 'N/A'),
                    'Profile': udata.get('profile', 'N/A'),
                    'Role': udata.get('role', 'user'),
                    'Threat Level': udata.get('current_threat_level', 'LOW')
                })
            
            df = pd.DataFrame(user_list)
            st.dataframe(df, use_container_width=True)
            
            # Action to delete or edit user (simplified)
            selected_user = st.selectbox("Select user to manage", df['Username'].tolist())
            col_reset, col_del = st.columns(2)
            with col_reset:
                if st.button("Reset User Threat Level"):
                    st.info(f"Resetting threat level for {selected_user}...")
            with col_del:
                if st.button("Delete User", type="primary"):
                    st.warning(f"Deletion functionality for {selected_user} coming soon!")
        else:
            st.info("No users found in the database.")

        st.divider()
        st.subheader("➕ Add New User")
        
        with st.form("add_user_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_username = st.text_input("Username")
                new_name = st.text_input("Full Name")
                new_email = st.text_input("Email")
                new_password = st.text_input("Initial Password", type="password")
            
            with col2:
                new_profile = st.selectbox("Profile Type", 
                    ["Student", "Professional", "Staff", "High-Risk Individual"])
                new_role = st.selectbox("Role", ["user", "admin"])
                initial_threat = st.selectbox("Initial Threat Level", ["LOW", "MEDIUM", "HIGH"])
                initial_privacy = st.slider("Initial Privacy Score", 0.0, 1.0, 0.75)
            
            security_q = st.text_input("Security Question", value="Master Key?")
            security_a = st.text_input("Security Answer", value="admin123")
            
            submitted = st.form_submit_button("Create User")
            
            if submitted and new_username and new_name and new_password:
                user_data = {
                    'username': new_username,
                    'password': new_password,
                    'email': new_email,
                    'name': new_name,
                    'profile': new_profile,
                    'role': new_role,
                    'current_threat_level': initial_threat,
                    'privacy_score': initial_privacy,
                    'security_question': security_q,
                    'security_answer': security_a
                }
                
                try:
                    user_id = f"user_{hashlib.md5(new_username.encode()).hexdigest()[:8]}"
                    self.db_manager.add_user(user_id, user_data)
                    st.success(f"✅ User '{new_name}' created successfully! (ID: {user_id})")
                    st.experimental_rerun()
                except Exception as e:
                    st.error(f"Error creating user: {e}")
            elif submitted:
                st.warning("Please fill in all required fields (Username, Name, Password).")
    
    def _get_mock_dashboard_data(self, user_id: str) -> Dict:
        """Generate mock dashboard data for demo"""
        return {
            'current_protection_level': 'ENHANCED',
            'privacy_score': 0.82,
            'active_protections': {
                'location_spoofing': True,
                'content_filtering': True,
                'behavioral_monitoring': True,
                'network_protection': False,
                'emergency_alerts': False
            },
            'recent_threats': [
                {'threat_level': 'MEDIUM', 'timestamp': '2024-01-29T10:00:00'},
                {'threat_level': 'LOW', 'timestamp': '2024-01-29T08:30:00'}
            ]
        }
    
    def _get_mock_privacy_status(self, user_id: str) -> Dict:
        """Generate mock privacy status for demo"""
        return {
            'current_privacy_mode': 'ENHANCED',
            'privacy_score': 0.78,
            'active_protections': {
                'location_spoofing': True,
                'content_filtering': True,
                'network_protection': False,
                'behavioral_monitoring': True,
                'emergency_alerts': False
            }
        }
    
    def _get_mock_system_status(self) -> Dict:
        """Generate mock system status for demo"""
        return {
            'system_health': 'HEALTHY',
            'uptime_hours': 720.5,
            'active_users': 156,
            'performance_metrics': {
                'average_response_time': 0.85,
                'total_threats_detected': 2847,
                'total_posts_analyzed': 5632,
                'total_locations_spoofed': 1923
            },
            'ai_components_status': {
                'threat_detector': 'OPERATIONAL',
                'social_analyzer': 'OPERATIONAL', 
                'location_spoofer': 'OPERATIONAL',
                'privacy_controller': 'OPERATIONAL'
            }
        }
    
    def _get_mock_automation_stats(self) -> Dict:
        """Generate mock automation statistics for demo"""
        return {
            'total_users_protected': 156,
            'total_threats_processed': 2847,
            'threat_level_distribution': {
                'LOW': 1245,
                'MEDIUM': 892,
                'HIGH': 456,
                'CRITICAL': 89
            },
            'average_privacy_score': 0.78
        }

if __name__ == "__main__":
    app = CompleteDemoApplication()
    app.run_complete_demo()

