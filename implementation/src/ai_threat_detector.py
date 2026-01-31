"""
AI-Enhanced Threat Detection System
Core module for cyber-stalking prevention
"""

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pandas as pd
from datetime import datetime, timedelta

class ThreatDetector:
    def __init__(self):
        self.model = IsolationForest(contamination=0.1, random_state=42)
        self.scaler = StandardScaler()
        self.risk_threshold = 0.7
        
    def extract_features(self, user_data):
        """Extract behavioral features for threat detection"""
        features = {
            'location_access_frequency': user_data.get('location_requests', 0),
            'unusual_time_access': self._check_unusual_times(user_data.get('access_times', [])),
            'app_permission_changes': user_data.get('permission_changes', 0),
            'social_media_activity': user_data.get('social_posts', 0),
            'device_location_sharing': user_data.get('sharing_enabled', 0)
        }
        return np.array(list(features.values())).reshape(1, -1)
    
    def _check_unusual_times(self, access_times):
        """Detect unusual access patterns"""
        if not access_times:
            return 0
        
        unusual_count = 0
        for time_str in access_times:
            hour = datetime.strptime(time_str, '%H:%M').hour
            if hour < 6 or hour > 23:  # Late night/early morning access
                unusual_count += 1
        
        return unusual_count / len(access_times) if access_times else 0
    
    def predict_threat_level(self, user_data):
        """Predict stalking threat level using AI"""
        features = self.extract_features(user_data)
        features_scaled = self.scaler.fit_transform(features)
        
        # Anomaly detection
        anomaly_score = self.model.decision_function(features_scaled)[0]
        
        # Convert to risk score (0-1)
        risk_score = max(0, min(1, (1 - anomaly_score) / 2))
        
        return {
            'risk_score': risk_score,
            'threat_level': self._categorize_threat(risk_score),
            'recommendations': self._generate_recommendations(risk_score, user_data)
        }
    
    def _categorize_threat(self, risk_score):
        """Categorize threat level"""
        if risk_score < 0.3:
            return 'LOW'
        elif risk_score < 0.7:
            return 'MEDIUM'
        else:
            return 'HIGH'
    
    def _generate_recommendations(self, risk_score, user_data):
        """Generate AI-powered recommendations"""
        recommendations = []
        
        if risk_score > 0.5:
            recommendations.append("Enable location spoofing")
            recommendations.append("Review social media privacy settings")
        
        if user_data.get('sharing_enabled', 0) > 0.5:
            recommendations.append("Disable location sharing in apps")
        
        if risk_score > 0.7:
            recommendations.append("Consider temporary social media break")
            recommendations.append("Enable advanced privacy mode")
        
        return recommendations

class PrivacyAutomation:
    def __init__(self):
        self.context_rules = {}
        
    def auto_adjust_privacy(self, context, threat_level):
        """Automatically adjust privacy settings based on AI analysis"""
        settings = {
            'location_sharing': False,
            'social_media_visibility': 'friends_only',
            'app_permissions': 'restricted'
        }
        
        if threat_level == 'HIGH':
            settings.update({
                'location_spoofing': True,
                'social_media_visibility': 'private',
                'emergency_mode': True
            })
        
        return settings
    
    def generate_fake_location(self, real_location, user_patterns):
        """Generate believable fake location using AI"""
        # Simple implementation - in real system, use more sophisticated ML
        fake_locations = [
            {'lat': real_location['lat'] + 0.01, 'lng': real_location['lng'] + 0.01, 'name': 'Library'},
            {'lat': real_location['lat'] - 0.01, 'lng': real_location['lng'] - 0.01, 'name': 'Study Hall'},
            {'lat': real_location['lat'] + 0.005, 'lng': real_location['lng'] - 0.005, 'name': 'Campus Center'}
        ]
        
        return fake_locations[hash(str(datetime.now().hour)) % len(fake_locations)]
