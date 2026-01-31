"""
AI-Powered Social Media Analyzer
Detects location leaks and privacy risks in social media content
"""

import re
import json
from datetime import datetime
import nltk
from textblob import TextBlob

class SocialMediaAnalyzer:
    def __init__(self):
        self.location_patterns = [
            r'\b(?:at|in|near|visiting|@)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'\b(?:latitude|lat|longitude|lng|coordinates)\s*:?\s*([-+]?\d*\.?\d+)',
            r'\b(?:GPS|location|address)\s*:?\s*([^,\n]+)',
            r'#(?:location|place|venue)(\w+)',
        ]
        self.time_patterns = [
            r'\b(?:at|around|by)\s+(\d{1,2}:\d{2}(?:\s*[AaPp][Mm])?)',
            r'\b(?:today|tomorrow|yesterday|now|currently)',
            r'\b(?:morning|afternoon|evening|night|midnight)',
        ]
        self.risk_keywords = [
            'home', 'house', 'apartment', 'dorm', 'room', 'address',
            'alone', 'by myself', 'nobody here', 'empty house',
            'schedule', 'routine', 'always', 'every day', 'usually'
        ]
    
    def analyze_post(self, post_content, metadata=None):
        """Analyze social media post for privacy risks"""
        analysis = {
            'risk_score': 0.0,
            'detected_locations': [],
            'time_indicators': [],
            'privacy_risks': [],
            'recommendations': []
        }
        
        # Location detection
        locations = self._extract_locations(post_content)
        analysis['detected_locations'] = locations
        if locations:
            analysis['risk_score'] += 0.3
        
        # Time pattern detection
        times = self._extract_time_patterns(post_content)
        analysis['time_indicators'] = times
        if times:
            analysis['risk_score'] += 0.2
        
        # Risk keyword analysis
        risks = self._analyze_risk_keywords(post_content)
        analysis['privacy_risks'] = risks
        analysis['risk_score'] += len(risks) * 0.1
        
        # Sentiment analysis for vulnerability indicators
        sentiment = TextBlob(post_content).sentiment
        if sentiment.polarity < -0.3:  # Negative sentiment
            analysis['risk_score'] += 0.1
            analysis['privacy_risks'].append('Emotional vulnerability detected')
        
        # Generate recommendations
        analysis['recommendations'] = self._generate_recommendations(analysis)
        
        return analysis
    
    def _extract_locations(self, text):
        """Extract potential location information"""
        locations = []
        for pattern in self.location_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            locations.extend(matches)
        return list(set(locations))
    
    def _extract_time_patterns(self, text):
        """Extract time-related information"""
        times = []
        for pattern in self.time_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            times.extend(matches)
        return list(set(times))
    
    def _analyze_risk_keywords(self, text):
        """Analyze for high-risk keywords"""
        risks = []
        text_lower = text.lower()
        for keyword in self.risk_keywords:
            if keyword in text_lower:
                risks.append(f"Risk keyword detected: {keyword}")
        return risks
    
    def _generate_recommendations(self, analysis):
        """Generate privacy recommendations"""
        recommendations = []
        
        if analysis['detected_locations']:
            recommendations.append("Remove specific location references")
        
        if analysis['time_indicators']:
            recommendations.append("Avoid posting real-time activities")
        
        if analysis['risk_score'] > 0.5:
            recommendations.append("Consider making this post private")
            recommendations.append("Review your location sharing settings")
        
        if 'alone' in str(analysis['privacy_risks']).lower():
            recommendations.append("Avoid posting when you're alone")
        
        return recommendations
    
    def batch_analyze_profile(self, posts_data):
        """Analyze entire social media profile for patterns"""
        profile_analysis = {
            'total_posts': len(posts_data),
            'high_risk_posts': 0,
            'location_frequency': {},
            'posting_patterns': {},
            'overall_risk_score': 0.0
        }
        
        total_risk = 0
        for post in posts_data:
            analysis = self.analyze_post(post['content'], post.get('metadata'))
            total_risk += analysis['risk_score']
            
            if analysis['risk_score'] > 0.5:
                profile_analysis['high_risk_posts'] += 1
            
            # Track location frequency
            for location in analysis['detected_locations']:
                profile_analysis['location_frequency'][location] = \
                    profile_analysis['location_frequency'].get(location, 0) + 1
        
        profile_analysis['overall_risk_score'] = total_risk / len(posts_data) if posts_data else 0
        
        return profile_analysis
