"""
Demo Application - AI-Enhanced Cyber-Stalking Prevention
Main application integrating all AI components
"""

import streamlit as st
import json
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

# Import our AI modules
import sys
import os
sys.path.append(os.path.dirname(__file__))

from ai_threat_detector import ThreatDetector
from social_media_analyzer import SocialMediaAnalyzer
from location_spoofer import LocationSpoofer

class CyberStalkingPreventionDemo:
    def __init__(self):
        self.threat_detector = ThreatDetector()
        self.social_analyzer = SocialMediaAnalyzer()
        self.location_spoofer = LocationSpoofer()
        
        # Initialize session state
        if 'user_data' not in st.session_state:
            st.session_state.user_data = {
                'location_requests': 0,
                'access_times': [],
                'permission_changes': 0,
                'social_posts': 0,
                'sharing_enabled': 0
            }
    
    def run_demo(self):
        """Main demo application"""
        st.set_page_config(
            page_title="AI Cyber-Stalking Prevention",
            page_icon="🛡️",
            layout="wide"
        )
        
        st.title("🛡️ AI-Enhanced Cyber-Stalking Prevention System")
        st.markdown("**Proactive Location Privacy Protection for Students**")
        
        # Sidebar for navigation
        st.sidebar.title("Navigation")
        demo_mode = st.sidebar.selectbox(
            "Select Demo Mode",
            ["Threat Detection", "Social Media Analysis", "Location Spoofing", "Dashboard"]
        )
        
        if demo_mode == "Threat Detection":
            self.threat_detection_demo()
        elif demo_mode == "Social Media Analysis":
            self.social_media_demo()
        elif demo_mode == "Location Spoofing":
            self.location_spoofing_demo()
        else:
            self.dashboard_demo()
    
    def threat_detection_demo(self):
        """Demonstrate AI threat detection"""
        st.header("🎯 AI Threat Detection Engine")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("User Behavior Input")
            
            location_requests = st.slider("Location Access Requests (last 24h)", 0, 50, 5)
            
            access_times = st.multiselect(
                "Unusual Access Times",
                ["02:00", "03:30", "04:15", "23:45", "01:20"],
                default=[]
            )
            
            permission_changes = st.slider("App Permission Changes", 0, 10, 1)
            social_posts = st.slider("Social Media Posts with Location", 0, 20, 3)
            sharing_enabled = st.slider("Location Sharing Apps Active", 0, 10, 2) / 10
            
            if st.button("Analyze Threat Level"):
                user_data = {
                    'location_requests': location_requests,
                    'access_times': access_times,
                    'permission_changes': permission_changes,
                    'social_posts': social_posts,
                    'sharing_enabled': sharing_enabled
                }
                
                result = self.threat_detector.predict_threat_level(user_data)
                st.session_state.threat_result = result
        
        with col2:
            st.subheader("AI Analysis Results")
            
            if 'threat_result' in st.session_state:
                result = st.session_state.threat_result
                
                # Risk score visualization
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number+delta",
                    value = result['risk_score'],
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Threat Risk Score"},
                    delta = {'reference': 0.5},
                    gauge = {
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
                st.plotly_chart(fig)
                
                # Threat level
                threat_color = {
                    'LOW': 'green',
                    'MEDIUM': 'orange', 
                    'HIGH': 'red'
                }
                st.markdown(f"**Threat Level:** :{threat_color[result['threat_level']]}[{result['threat_level']}]")
                
                # Recommendations
                st.subheader("🔒 AI Recommendations")
                for rec in result['recommendations']:
                    st.write(f"• {rec}")
    
    def social_media_demo(self):
        """Demonstrate social media analysis"""
        st.header("📱 Social Media Privacy Analyzer")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Post Content Analysis")
            
            sample_posts = [
                "Just arrived at Central Library! Studying for finals 📚",
                "Home alone tonight, parents are out of town until Sunday",
                "At Starbucks on 5th Street, come join me! GPS: 40.7589, -73.9851",
                "My daily routine: gym at 6am, then classes until 3pm",
                "Feeling lonely in my dorm room 302, Building A"
            ]
            
            selected_post = st.selectbox("Select Sample Post", 
                                       ["Custom Post"] + sample_posts)
            
            if selected_post == "Custom Post":
                post_content = st.text_area("Enter your social media post:", 
                                          height=100)
            else:
                post_content = selected_post
                st.text_area("Post Content:", value=post_content, height=100)
            
            if st.button("Analyze Post Privacy"):
                if post_content:
                    analysis = self.social_analyzer.analyze_post(post_content)
                    st.session_state.social_analysis = analysis
        
        with col2:
            st.subheader("Privacy Risk Analysis")
            
            if 'social_analysis' in st.session_state:
                analysis = st.session_state.social_analysis
                
                # Risk score
                risk_color = 'red' if analysis['risk_score'] > 0.7 else 'orange' if analysis['risk_score'] > 0.3 else 'green'
                st.metric("Privacy Risk Score", f"{analysis['risk_score']:.2f}", 
                         delta_color=risk_color)
                
                # Detected issues
                if analysis['detected_locations']:
                    st.warning("🌍 **Locations Detected:**")
                    for loc in analysis['detected_locations']:
                        st.write(f"• {loc}")
                
                if analysis['time_indicators']:
                    st.warning("⏰ **Time Information:**")
                    for time in analysis['time_indicators']:
                        st.write(f"• {time}")
                
                if analysis['privacy_risks']:
                    st.error("⚠️ **Privacy Risks:**")
                    for risk in analysis['privacy_risks']:
                        st.write(f"• {risk}")
                
                # Recommendations
                st.subheader("💡 Privacy Recommendations")
                for rec in analysis['recommendations']:
                    st.write(f"✅ {rec}")
    
    def location_spoofing_demo(self):
        """Demonstrate location spoofing"""
        st.header("📍 Intelligent Location Spoofer")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Real Location Input")
            
            real_lat = st.number_input("Real Latitude", value=40.7589, format="%.6f")
            real_lng = st.number_input("Real Longitude", value=-73.9851, format="%.6f")
            
            obfuscation_level = st.selectbox(
                "Obfuscation Level",
                ["low", "medium", "high", "extreme"]
            )
            
            time_context = st.selectbox(
                "Time Context",
                ["Morning Classes", "Lunch Break", "Afternoon Study", "Evening Activities", "Late Night"]
            )
            
            if st.button("Generate Fake Location"):
                real_location = {'lat': real_lat, 'lng': real_lng}
                
                # Generate believable fake location
                fake_location = self.location_spoofer.generate_believable_location(
                    "demo_user", real_location, time_context
                )
                
                # Generate obfuscated location
                obfuscated = self.location_spoofer.obfuscate_real_location(
                    real_location, obfuscation_level
                )
                
                st.session_state.location_results = {
                    'real': real_location,
                    'fake': fake_location,
                    'obfuscated': obfuscated
                }
        
        with col2:
            st.subheader("Generated Locations")
            
            if 'location_results' in st.session_state:
                results = st.session_state.location_results
                
                # Create map visualization
                map_data = pd.DataFrame([
                    {
                        'lat': results['real']['lat'],
                        'lon': results['real']['lng'],
                        'type': 'Real Location',
                        'color': 'red'
                    },
                    {
                        'lat': results['fake']['lat'],
                        'lon': results['fake']['lng'],
                        'type': f"Fake Location ({results['fake']['location_name']})",
                        'color': 'blue'
                    },
                    {
                        'lat': results['obfuscated']['lat'],
                        'lon': results['obfuscated']['lng'],
                        'type': f"Obfuscated ({results['obfuscated']['obfuscation_level']})",
                        'color': 'green'
                    }
                ])
                
                fig = px.scatter_mapbox(
                    map_data,
                    lat="lat",
                    lon="lon",
                    color="type",
                    hover_name="type",
                    zoom=15,
                    height=400
                )
                fig.update_layout(mapbox_style="open-street-map")
                st.plotly_chart(fig, use_container_width=True)
                
                # Location details
                st.subheader("📊 Location Details")
                
                col_real, col_fake, col_obf = st.columns(3)
                
                with col_real:
                    st.metric("Real Location", 
                             f"{results['real']['lat']:.4f}, {results['real']['lng']:.4f}")
                
                with col_fake:
                    st.metric("Fake Location", 
                             f"{results['fake']['lat']:.4f}, {results['fake']['lng']:.4f}")
                    st.caption(f"Context: {results['fake']['location_name']}")
                
                with col_obf:
                    st.metric("Obfuscated", 
                             f"{results['obfuscated']['lat']:.4f}, {results['obfuscated']['lng']:.4f}")
                    st.caption(f"Level: {results['obfuscated']['obfuscation_level']}")
    
    def dashboard_demo(self):
        """Main dashboard with all components"""
        st.header("📊 AI Protection Dashboard")
        
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Current Threat Level", "MEDIUM", delta="↑ from LOW")
        with col2:
            st.metric("Protected Posts", "15", delta="3 today")
        with col3:
            st.metric("Location Requests Blocked", "8", delta="2 recent")
        with col4:
            st.metric("Privacy Score", "85%", delta="↑ 5%")
        
        # Charts row
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Threat Level Over Time")
            
            # Generate sample data
            dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
            threat_scores = [0.2 + 0.3 * abs(i % 7 - 3) / 3 + 0.1 * (i % 3) for i in range(30)]
            
            df = pd.DataFrame({'Date': dates, 'Threat Score': threat_scores})
            
            fig = px.line(df, x='Date', y='Threat Score', 
                         title="AI Threat Detection Over Time")
            fig.add_hline(y=0.7, line_dash="dash", line_color="red", 
                         annotation_text="High Risk Threshold")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("🛡️ Protection Actions")
            
            actions = ['Location Spoofed', 'Post Blocked', 'Privacy Auto-Adjusted', 'Alert Sent']
            counts = [12, 5, 8, 3]
            
            fig = px.bar(x=actions, y=counts, title="AI Protection Actions (Last 7 Days)")
            st.plotly_chart(fig, use_container_width=True)
        
        # Recent activity
        st.subheader("🔔 Recent AI Actions")
        
        recent_actions = [
            {"Time": "2 min ago", "Action": "Location spoofed", "Details": "Generated fake library location"},
            {"Time": "15 min ago", "Action": "Post analyzed", "Details": "High-risk content detected and blocked"},
            {"Time": "1 hour ago", "Action": "Privacy adjusted", "Details": "Auto-enabled location obfuscation"},
            {"Time": "3 hours ago", "Action": "Threat detected", "Details": "Unusual access pattern identified"}
        ]
        
        df_actions = pd.DataFrame(recent_actions)
        st.dataframe(df_actions, use_container_width=True)

if __name__ == "__main__":
    demo = CyberStalkingPreventionDemo()
    demo.run_demo()
