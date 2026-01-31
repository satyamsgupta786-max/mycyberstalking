# implementation/src/advanced_threat_detector.py
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import joblib
from datetime import datetime, timedelta
import logging

class AdvancedThreatDetector:
    def __init__(self):
        self.isolation_forest = IsolationForest(
            contamination=0.1, 
            random_state=42,
            n_estimators=200,
            max_samples='auto'
        )
        self.random_forest = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            max_depth=10
        )
        self.scaler = StandardScaler()
        self.feature_scaler = MinMaxScaler()
        self.is_trained = False
        self.feature_importance = {}
        
    def extract_advanced_features(self, user_data):
        """Extract comprehensive behavioral features"""
        features = {}
        
        # Basic behavioral features
        features['location_requests_24h'] = user_data.get('location_requests', 0)
        features['location_requests_7d'] = user_data.get('location_requests_week', 0)
        features['permission_changes'] = user_data.get('permission_changes', 0)
        features['social_posts_with_location'] = user_data.get('social_posts', 0)
        features['sharing_enabled_apps'] = user_data.get('sharing_enabled', 0)
        
        # Time-based features
        access_times = user_data.get('access_times', [])
        features['unusual_time_access'] = self._analyze_time_patterns(access_times)
        features['night_access_frequency'] = self._count_night_access(access_times)
        features['weekend_activity'] = user_data.get('weekend_activity', 0)
        
        # Behavioral patterns
        features['app_usage_variance'] = self._calculate_usage_variance(user_data.get('app_usage', {}))
        features['location_clustering'] = self._analyze_location_clustering(user_data.get('locations', []))
        features['social_media_frequency'] = user_data.get('social_frequency', 0)
        
        # Device and network features
        features['device_changes'] = user_data.get('device_changes', 0)
        features['network_changes'] = user_data.get('network_changes', 0)
        features['vpn_usage'] = user_data.get('vpn_usage', 0)
        
        # Privacy behavior
        features['privacy_settings_changes'] = user_data.get('privacy_changes', 0)
        features['account_visibility'] = user_data.get('account_visibility', 1)  # 0=private, 1=public
        
        return np.array(list(features.values())).reshape(1, -1), list(features.keys())
    
    def _analyze_time_patterns(self, access_times):
        """Analyze unusual time access patterns"""
        if not access_times:
            return 0
        
        unusual_count = 0
        for time_str in access_times:
            try:
                hour = int(time_str.split(':')[0])
                # Consider 11PM - 6AM as unusual
                if hour >= 23 or hour <= 6:
                    unusual_count += 1
            except:
                continue
        
        return unusual_count / len(access_times) if access_times else 0
    
    def _count_night_access(self, access_times):
        """Count late night access attempts"""
        night_count = 0
        for time_str in access_times:
            try:
                hour = int(time_str.split(':')[0])
                if 0 <= hour <= 4:  # Deep night hours
                    night_count += 1
            except:
                continue
        return night_count
    
    def _calculate_usage_variance(self, app_usage):
        """Calculate variance in app usage patterns"""
        if not app_usage:
            return 0
        
        usage_values = list(app_usage.values())
        return np.var(usage_values) if len(usage_values) > 1 else 0
    
    def _analyze_location_clustering(self, locations):
        """Analyze location clustering patterns"""
        if len(locations) < 3:
            return 0
        
        # Calculate variance in location coordinates
        lats = [loc.get('lat', 0) for loc in locations]
        lngs = [loc.get('lng', 0) for loc in locations]
        
        lat_var = np.var(lats) if lats else 0
        lng_var = np.var(lngs) if lngs else 0
        
        # Low variance indicates clustering (suspicious)
        return 1 / (1 + lat_var + lng_var)
    
    def train_model(self, training_data):
        """Train the threat detection model"""
        X_features = []
        y_labels = []
        
        for data_point in training_data:
            features, _ = self.extract_advanced_features(data_point['user_data'])
            X_features.append(features[0])
            y_labels.append(data_point['is_threat'])  # 0=safe, 1=threat
        
        X = np.array(X_features)
        y = np.array(y_labels)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train models
        self.isolation_forest.fit(X_train_scaled)
        self.random_forest.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = self.random_forest.predict(X_test_scaled)
        print("Classification Report:")
        print(classification_report(y_test, y_pred))
        
        # Feature importance
        feature_names = self.extract_advanced_features({'location_requests': 0})[1]
        self.feature_importance = dict(zip(feature_names, self.random_forest.feature_importances_))
        
        self.is_trained = True
        
        # Save model
        self.save_model()
    
    def predict_threat_level(self, user_data):
        """Advanced threat prediction with multiple algorithms"""
        features, feature_names = self.extract_advanced_features(user_data)
        
        if self.is_trained:
            features_scaled = self.scaler.transform(features)
            
            # Isolation Forest (anomaly detection)
            anomaly_score = self.isolation_forest.decision_function(features_scaled)[0]
            is_anomaly = self.isolation_forest.predict(features_scaled)[0] == -1
            
            # Random Forest (classification)
            threat_probability = self.random_forest.predict_proba(features_scaled)[0][1]
            
            # Combine scores
            combined_score = (threat_probability + (1 - (anomaly_score + 1) / 2)) / 2
        else:
            # Fallback to rule-based scoring
            combined_score = self._rule_based_scoring(features[0])
        
        # Determine threat level
        if combined_score < 0.3:
            threat_level = 'LOW'
            color = 'green'
        elif combined_score < 0.7:
            threat_level = 'MEDIUM'
            color = 'orange'
        else:
            threat_level = 'HIGH'
            color = 'red'
        
        # Generate detailed recommendations
        recommendations = self._generate_advanced_recommendations(
            combined_score, user_data, feature_names, features[0]
        )
        
        return {
            'risk_score': float(combined_score),
            'threat_level': threat_level,
            'threat_color': color,
            'recommendations': recommendations,
            'feature_analysis': self._analyze_risk_factors(feature_names, features[0]),
            'confidence': self._calculate_confidence(combined_score),
            'timestamp': datetime.now().isoformat()
        }
    
    def _rule_based_scoring(self, features):
        """Fallback rule-based scoring when model isn't trained"""
        score = 0
        
        # Weight different features
        weights = [0.2, 0.15, 0.1, 0.15, 0.1, 0.15, 0.05, 0.05, 0.05]
        
        for i, (feature, weight) in enumerate(zip(features[:len(weights)], weights)):
            normalized_feature = min(1.0, feature / 10.0)  # Normalize to 0-1
            score += normalized_feature * weight
        
        return min(1.0, score)
    
    def _generate_advanced_recommendations(self, risk_score, user_data, feature_names, features):
        """Generate contextual recommendations based on risk factors"""
        recommendations = []
        
        # High-priority recommendations
        if risk_score > 0.7:
            recommendations.extend([
                "🚨 IMMEDIATE: Enable emergency privacy mode",
                "🔒 CRITICAL: Disable all location sharing immediately",
                "📱 URGENT: Review and restrict app permissions",
                "🛡️ ESSENTIAL: Consider temporary social media deactivation"
            ])
        
        # Medium-priority recommendations
        elif risk_score > 0.4:
            recommendations.extend([
                "⚠️ Enable intelligent location spoofing",
                "🔐 Review privacy settings across all platforms",
                "📊 Monitor unusual access patterns",
                "🎯 Limit location-based social media posts"
            ])
        
        # Feature-specific recommendations
        for i, (feature_name, feature_value) in enumerate(zip(feature_names, features)):
            if feature_value > 0.5:  # High feature value
                if 'unusual_time' in feature_name:
                    recommendations.append("🌙 Avoid app usage during unusual hours")
                elif 'social_posts' in feature_name:
                    recommendations.append("📝 Reduce location sharing in social posts")
                elif 'permission_changes' in feature_name:
                    recommendations.append("🔧 Stabilize app permission settings")
        
        return list(set(recommendations))  # Remove duplicates
    
    def _analyze_risk_factors(self, feature_names, features):
        """Analyze which factors contribute most to risk"""
        risk_factors = []
        
        for name, value in zip(feature_names, features):
            if value > 0.3:  # Significant contribution
                risk_level = "HIGH" if value > 0.7 else "MEDIUM"
                risk_factors.append({
                    'factor': name.replace('_', ' ').title(),
                    'value': float(value),
                    'risk_level': risk_level
                })
        
        return sorted(risk_factors, key=lambda x: x['value'], reverse=True)
    
    def _calculate_confidence(self, risk_score):
        """Calculate confidence in the prediction"""
        if self.is_trained:
            return 0.9  # High confidence with trained model
        else:
            return 0.6  # Medium confidence with rule-based
    
    def save_model(self):
        """Save trained model to disk"""
        model_data = {
            'isolation_forest': self.isolation_forest,
            'random_forest': self.random_forest,
            'scaler': self.scaler,
            'feature_importance': self.feature_importance,
            'is_trained': self.is_trained
        }
        joblib.dump(model_data, 'models/advanced_threat_detector.pkl')
        logging.info("Advanced threat detection model saved")
    
    def load_model(self):
        """Load trained model from disk"""
        try:
            model_data = joblib.load('models/advanced_threat_detector.pkl')
            self.isolation_forest = model_data['isolation_forest']
            self.random_forest = model_data['random_forest']
            self.scaler = model_data['scaler']
            self.feature_importance = model_data['feature_importance']
            self.is_trained = model_data['is_trained']
            logging.info("Advanced threat detection model loaded")
        except FileNotFoundError:
            logging.warning("No saved model found, using default configuration")
