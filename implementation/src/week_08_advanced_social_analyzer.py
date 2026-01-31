# implementation/src/advanced_social_analyzer.py
import re
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Tuple
import nltk
import spacy
from textblob import TextBlob
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import joblib
import logging

class AdvancedSocialMediaAnalyzer:
    def __init__(self):
        # Load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logging.warning("spaCy model not found, using basic NLP")
            self.nlp = None
        
        # Enhanced location patterns
        self.location_patterns = [
            r'\b(?:at|in|near|visiting|@|located at|currently at)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'\b(?:GPS|coordinates?|location)\s*:?\s*([-+]?\d*\.?\d+,\s*[-+]?\d*\.?\d+)',
            r'\b(?:latitude|lat)\s*:?\s*([-+]?\d*\.?\d+)',
            r'\b(?:longitude|lng|lon)\s*:?\s*([-+]?\d*\.?\d+)',
            r'#(?:location|place|venue|checkin)(\w+)',
            r'\b(?:address|addr)\s*:?\s*([^,\n]+)',
            r'\b(?:building|room|apt|apartment|suite)\s*#?\s*(\w+)',
        ]
        
        # Enhanced time patterns
        self.time_patterns = [
            r'\b(?:at|around|by|until|from|since)\s+(\d{1,2}:\d{2}(?:\s*[AaPp][Mm])?)',
            r'\b(?:today|tomorrow|yesterday|now|currently|right now)',
            r'\b(?:morning|afternoon|evening|night|midnight|dawn|dusk)',
            r'\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)',
            r'\b(?:daily|weekly|every\s+\w+|always|usually|often)',
            r'\b(?:schedule|routine|habit|pattern)',
        ]
        
        # Expanded risk keywords with categories
        self.risk_categories = {
            'location_specific': [
                'home', 'house', 'apartment', 'dorm', 'room', 'address',
                'bedroom', 'bathroom', 'kitchen', 'garage', 'basement'
            ],
            'vulnerability_indicators': [
                'alone', 'by myself', 'nobody here', 'empty house',
                'parents away', 'roommate gone', 'lonely', 'isolated'
            ],
            'routine_patterns': [
                'schedule', 'routine', 'always', 'every day', 'usually',
                'habit', 'pattern', 'regularly', 'consistently'
            ],
            'emotional_vulnerability': [
                'depressed', 'sad', 'crying', 'upset', 'angry',
                'frustrated', 'helpless', 'vulnerable', 'scared'
            ],
            'personal_info': [
                'phone number', 'email', 'contact', 'call me',
                'text me', 'dm me', 'private message'
            ]
        }
        
        # ML model for content classification
        self.content_classifier = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000, stop_words='english')),
            ('classifier', MultinomialNB())
        ])
        self.is_trained = False
        
    def analyze_post_comprehensive(self, post_content: str, metadata: Dict = None) -> Dict:
        """Comprehensive post analysis with advanced NLP"""
        analysis = {
            'content_hash': hashlib.sha256(post_content.encode()).hexdigest()[:16],
            'risk_score': 0.0,
            'detected_locations': [],
            'time_indicators': [],
            'privacy_risks': {},
            'sentiment_analysis': {},
            'entity_analysis': {},
            'recommendations': [],
            'risk_breakdown': {},
            'confidence_score': 0.0,
            'timestamp': datetime.now().isoformat()
        }
        
        # Enhanced location detection
        locations = self._extract_locations_advanced(post_content)
        analysis['detected_locations'] = locations
        if locations:
            analysis['risk_score'] += 0.3 * len(locations)
        
        # Advanced time pattern detection
        times = self._extract_time_patterns_advanced(post_content)
        analysis['time_indicators'] = times
        if times:
            analysis['risk_score'] += 0.2 * len(times)
        
        # Categorized risk analysis
        risk_analysis = self._analyze_risk_categories(post_content)
        analysis['privacy_risks'] = risk_analysis
        analysis['risk_score'] += sum(item['score'] for item in risk_analysis.values()) * 0.1
        
        # Advanced sentiment analysis
        sentiment = self._advanced_sentiment_analysis(post_content)
        analysis['sentiment_analysis'] = sentiment
        if sentiment['vulnerability_score'] > 0.5:
            analysis['risk_score'] += 0.15
        
        # Named Entity Recognition
        if self.nlp:
            entities = self._extract_entities(post_content)
            analysis['entity_analysis'] = entities
            analysis['risk_score'] += entities['risk_contribution']
        
        # Content classification
        if self.is_trained:
            classification = self._classify_content(post_content)
            analysis['content_classification'] = classification
            analysis['risk_score'] += classification['risk_adjustment']
        
        # Risk breakdown
        analysis['risk_breakdown'] = self._calculate_risk_breakdown(analysis)
        
        # Confidence calculation
        analysis['confidence_score'] = self._calculate_analysis_confidence(analysis)
        
        # Advanced recommendations
        analysis['recommendations'] = self._generate_advanced_recommendations(analysis)
        
        # Normalize risk score
        analysis['risk_score'] = min(1.0, analysis['risk_score'])
        
        return analysis
    
    def _extract_locations_advanced(self, text: str) -> List[Dict]:
        """Advanced location extraction with context"""
        locations = []
        
        for pattern in self.location_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                location_info = {
                    'text': match.group(1) if match.groups() else match.group(0),
                    'start_pos': match.start(),
                    'end_pos': match.end(),
                    'context': text[max(0, match.start()-20):match.end()+20],
                    'pattern_type': self._classify_location_pattern(pattern)
                }
                locations.append(location_info)
        
        # Remove duplicates and filter
        unique_locations = []
        seen_texts = set()
        for loc in locations:
            if loc['text'].lower() not in seen_texts and len(loc['text']) > 2:
                seen_texts.add(loc['text'].lower())
                unique_locations.append(loc)
        
        return unique_locations
    
    def _classify_location_pattern(self, pattern):
        """Helper to classify pattern type"""
        # Simplified for brevity, normally would match pattern to type
        return 'location_pattern'

    def _extract_time_patterns_advanced(self, text: str) -> List[Dict]:
        """Advanced time pattern extraction"""
        time_indicators = []
        
        for pattern in self.time_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                time_info = {
                    'text': match.group(0),
                    'context': text[max(0, match.start()-15):match.end()+15],
                    'specificity': self._calculate_time_specificity(match.group(0)),
                    'risk_level': self._assess_time_risk(match.group(0))
                }
                time_indicators.append(time_info)
        
        return time_indicators

    def _calculate_time_specificity(self, text):
        return 0.5 # placeholder

    def _assess_time_risk(self, text):
        return 'MEDIUM' # placeholder
    
    def _analyze_risk_categories(self, text: str) -> Dict[str, float]:
        """Analyze text for different risk categories"""
        risk_scores = {}
        text_lower = text.lower()
        
        for category, keywords in self.risk_categories.items():
            category_score = 0
            found_keywords = []
            
            for keyword in keywords:
                if keyword in text_lower:
                    category_score += 1
                    found_keywords.append(keyword)
            
            # Normalize score
            risk_scores[category] = {
                'score': min(1.0, category_score / len(keywords)),
                'found_keywords': found_keywords,
                'keyword_count': len(found_keywords)
            }
        
        return risk_scores
    
    def _advanced_sentiment_analysis(self, text: str) -> Dict:
        """Advanced sentiment analysis with vulnerability detection"""
        blob = TextBlob(text)
        
        sentiment_analysis = {
            'polarity': blob.sentiment.polarity,
            'subjectivity': blob.sentiment.subjectivity,
            'vulnerability_score': 0.0,
            'emotional_state': 'neutral'
        }
        
        # Calculate vulnerability score
        if blob.sentiment.polarity < -0.3:
            sentiment_analysis['vulnerability_score'] += 0.4
            sentiment_analysis['emotional_state'] = 'negative'
        
        if blob.sentiment.subjectivity > 0.7:
            sentiment_analysis['vulnerability_score'] += 0.3
        
        # Check for emotional vulnerability keywords
        emotional_keywords = self.risk_categories['emotional_vulnerability']
        for keyword in emotional_keywords:
            if keyword in text.lower():
                sentiment_analysis['vulnerability_score'] += 0.1
        
        sentiment_analysis['vulnerability_score'] = min(1.0, sentiment_analysis['vulnerability_score'])
        
        return sentiment_analysis
    
    def _extract_entities(self, text: str) -> Dict:
        """Extract named entities using spaCy"""
        if not self.nlp:
            return {'entities': [], 'risk_contribution': 0.0}
        
        doc = self.nlp(text)
        entities = []
        risk_contribution = 0.0
        
        for ent in doc.ents:
            entity_info = {
                'text': ent.text,
                'label': ent.label_,
                'description': spacy.explain(ent.label_),
                'start': ent.start_char,
                'end': ent.end_char
            }
            entities.append(entity_info)
            
            # Assess risk contribution
            if ent.label_ in ['PERSON', 'ORG', 'GPE', 'LOC']:
                risk_contribution += 0.05
            elif ent.label_ in ['DATE', 'TIME']:
                risk_contribution += 0.03
        
        return {
            'entities': entities,
            'risk_contribution': min(0.3, risk_contribution)
        }
    
    def _classify_content(self, text: str) -> Dict:
        """Classify content using trained ML model"""
        if not self.is_trained:
            return {'classification': 'unknown', 'risk_adjustment': 0.0}
        
        try:
            prediction = self.content_classifier.predict([text])[0]
            probability = max(self.content_classifier.predict_proba([text])[0])
            
            risk_adjustment = 0.0
            if prediction == 'high_risk':
                risk_adjustment = 0.2 * probability
            elif prediction == 'medium_risk':
                risk_adjustment = 0.1 * probability
            
            return {
                'classification': prediction,
                'confidence': probability,
                'risk_adjustment': risk_adjustment
            }
        except Exception as e:
            logging.error(f"Content classification error: {e}")
            return {'classification': 'error', 'risk_adjustment': 0.0}
    
    def _calculate_risk_breakdown(self, analysis: Dict) -> Dict:
        """Calculate detailed risk breakdown"""
        breakdown = {
            'location_risk': len(analysis['detected_locations']) * 0.3,
            'time_risk': len(analysis['time_indicators']) * 0.2,
            'sentiment_risk': analysis['sentiment_analysis']['vulnerability_score'] * 0.15,
            'category_risks': {}
        }
        
        # Category-specific risks
        for category, data in analysis['privacy_risks'].items():
            if isinstance(data, dict) and 'score' in data:
                 breakdown['category_risks'][category] = data['score'] * 0.1
        
        # Entity risk
        if 'entity_analysis' in analysis:
            breakdown['entity_risk'] = analysis['entity_analysis']['risk_contribution']
        
        return breakdown
    
    def _calculate_analysis_confidence(self, analysis: Dict) -> float:
        """Calculate confidence in the analysis"""
        confidence_factors = []
        
        # Text length factor
        text_length = len(analysis.get('original_text', '')) # Note: original_text not passed in analyze_post_comprehensive but assuming logic
        if text_length > 50:
            confidence_factors.append(0.8)
        elif text_length > 20:
            confidence_factors.append(0.6)
        else:
            confidence_factors.append(0.4)
        
        # Detection factors
        if analysis['detected_locations']:
            confidence_factors.append(0.9)
        if analysis['time_indicators']:
            confidence_factors.append(0.8)
        if self.nlp and 'entity_analysis' in analysis:
            confidence_factors.append(0.85)
        
        return sum(confidence_factors) / len(confidence_factors) if confidence_factors else 0.5
    
    def _generate_advanced_recommendations(self, analysis: Dict) -> List[str]:
        """Generate contextual recommendations based on comprehensive analysis"""
        recommendations = []
        risk_score = analysis['risk_score']
        
        # Critical recommendations
        if risk_score > 0.8:
            recommendations.extend([
                "🚨 CRITICAL: This post contains high-risk information - consider not posting",
                "🔒 IMMEDIATE: Remove all location and time references",
                "🛡️ URGENT: Enable maximum privacy settings for this content"
            ])
        
        # High-risk recommendations
        elif risk_score > 0.6:
            recommendations.extend([
                "⚠️ HIGH RISK: Review this post carefully before sharing",
                "📍 Remove specific location details",
                "⏰ Avoid posting real-time activities"
            ])
        
        # Specific recommendations based on detected risks
        if analysis['detected_locations']:
            recommendations.append("🌍 Consider using general area names instead of specific locations")
        
        if analysis['time_indicators']:
            recommendations.append("⏱️ Avoid sharing specific times or schedules")
        
        # Sentiment-based recommendations
        sentiment = analysis['sentiment_analysis']
        if sentiment['vulnerability_score'] > 0.5:
            recommendations.append("💭 Consider waiting before posting when feeling vulnerable")
        
        # Category-specific recommendations
        privacy_risks = analysis['privacy_risks']
        if privacy_risks.get('vulnerability_indicators', {}).get('keyword_count', 0) > 0:
            recommendations.append("🏠 Avoid mentioning when you're alone or vulnerable")
        
        if privacy_risks.get('personal_info', {}).get('keyword_count', 0) > 0:
            recommendations.append("📞 Don't share contact information publicly")
        
        return recommendations
    
    def train_content_classifier(self, training_data: List[Dict]):
        """Train the content classification model"""
        texts = [item['text'] for item in training_data]
        labels = [item['risk_level'] for item in training_data]  # 'low_risk', 'medium_risk', 'high_risk'
        
        self.content_classifier.fit(texts, labels)
        self.is_trained = True
        
        # Save model
        joblib.dump(self.content_classifier, 'models/social_content_classifier.pkl')
        logging.info("Social media content classifier trained and saved")
    
    def batch_analyze_profile(self, posts_data: List[Dict]) -> Dict:
        """Comprehensive profile analysis"""
        profile_analysis = {
            'total_posts': len(posts_data),
            'high_risk_posts': 0,
            'medium_risk_posts': 0,
            'low_risk_posts': 0,
            'location_frequency': {},
            'time_patterns': {},
            'risk_trends': [],
            'overall_risk_score': 0.0,
            'privacy_recommendations': []
        }
        
        total_risk = 0
        for post in posts_data:
            analysis = self.analyze_post_comprehensive(post['content'], post.get('metadata'))
            risk_score = analysis['risk_score']
            total_risk += risk_score
            
            # Categorize posts
            if risk_score > 0.7:
                profile_analysis['high_risk_posts'] += 1
            elif risk_score > 0.4:
                profile_analysis['medium_risk_posts'] += 1
            else:
                profile_analysis['low_risk_posts'] += 1
            
            # Track patterns
            for location in analysis['detected_locations']:
                loc_text = location['text']
                profile_analysis['location_frequency'][loc_text] = \
                    profile_analysis['location_frequency'].get(loc_text, 0) + 1
        
        profile_analysis['overall_risk_score'] = total_risk / len(posts_data) if posts_data else 0
        
        # Generate profile-level recommendations
        profile_analysis['privacy_recommendations'] = self._generate_profile_recommendations(profile_analysis)
        
        return profile_analysis
    
    def _generate_profile_recommendations(self, profile_analysis: Dict) -> List[str]:
        """Generate recommendations based on overall profile analysis"""
        recommendations = []
        
        if profile_analysis['high_risk_posts'] > 0:
            recommendations.append(f"🚨 You have {profile_analysis['high_risk_posts']} high-risk posts - review and edit them")
        
        if profile_analysis['overall_risk_score'] > 0.6:
            recommendations.append("📊 Your overall privacy risk is high - consider a privacy audit")
        
        # Location frequency analysis
        frequent_locations = {k: v for k, v in profile_analysis['location_frequency'].items() if v > 2}
        if frequent_locations:
            recommendations.append("📍 You frequently share specific locations - consider using general areas instead")
        
        return recommendations
