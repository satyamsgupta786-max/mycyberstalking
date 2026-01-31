# implementation/src/advanced_location_spoofer.py
import random
import math
import json
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from geopy.distance import geodesic
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
import joblib
import logging

class IntelligentLocationSpoofer:
    def __init__(self):
        # Expanded campus location database
        self.campus_locations = {
            'academic': {
                'main_library': {'lat': 40.7589, 'lng': -73.9851, 'radius': 0.002, 'hours': (6, 24)},
                'science_library': {'lat': 40.7591, 'lng': -73.9849, 'radius': 0.001, 'hours': (8, 22)},
                'computer_lab_a': {'lat': 40.7587, 'lng': -73.9853, 'radius': 0.0015, 'hours': (7, 23)},
                'computer_lab_b': {'lat': 40.7593, 'lng': -73.9847, 'radius': 0.001, 'hours': (8, 20)},
                'study_hall_1': {'lat': 40.7585, 'lng': -73.9855, 'radius': 0.001, 'hours': (6, 24)},
                'study_hall_2': {'lat': 40.7595, 'lng': -73.9845, 'radius': 0.001, 'hours': (8, 22)},
                'lecture_hall_a': {'lat': 40.7588, 'lng': -73.9852, 'radius': 0.0008, 'hours': (8, 18)},
                'lecture_hall_b': {'lat': 40.7592, 'lng': -73.9848, 'radius': 0.0008, 'hours': (8, 18)},
            },
            'dining': {
                'main_cafeteria': {'lat': 40.7590, 'lng': -73.9850, 'radius': 0.001, 'hours': (7, 21)},
                'coffee_shop': {'lat': 40.7586, 'lng': -73.9854, 'radius': 0.0005, 'hours': (6, 20)},
                'food_court': {'lat': 40.7594, 'lng': -73.9846, 'radius': 0.0012, 'hours': (10, 22)},
                'student_union': {'lat': 40.7591, 'lng': -73.9851, 'radius': 0.0015, 'hours': (8, 23)},
            },
            'recreation': {
                'main_gym': {'lat': 40.7587, 'lng': -73.9853, 'radius': 0.0015, 'hours': (5, 23)},
                'swimming_pool': {'lat': 40.7589, 'lng': -73.9855, 'radius': 0.0008, 'hours': (6, 22)},
                'tennis_courts': {'lat': 40.7595, 'lng': -73.9843, 'radius': 0.002, 'hours': (6, 21)},
                'basketball_court': {'lat': 40.7583, 'lng': -73.9857, 'radius': 0.001, 'hours': (6, 22)},
            },
            'residential': {
                'dorm_area_north': {'lat': 40.7596, 'lng': -73.9844, 'radius': 0.003, 'hours': (0, 24)},
                'dorm_area_south': {'lat': 40.7582, 'lng': -73.9858, 'radius': 0.003, 'hours': (0, 24)},
                'graduate_housing': {'lat': 40.7598, 'lng': -73.9842, 'radius': 0.002, 'hours': (0, 24)},
            },
            'services': {
                'health_center': {'lat': 40.7584, 'lng': -73.9856, 'radius': 0.0008, 'hours': (8, 17)},
                'bookstore': {'lat': 40.7592, 'lng': -73.9849, 'radius': 0.0006, 'hours': (9, 18)},
                'admin_building': {'lat': 40.7590, 'lng': -73.9852, 'radius': 0.001, 'hours': (8, 17)},
                'parking_garage': {'lat': 40.7586, 'lng': -73.9848, 'radius': 0.002, 'hours': (0, 24)},
            }
        }
        
        # User behavior learning
        self.user_patterns = {}
        self.location_history = {}
        self.believability_model = None
        
        # Advanced spoofing parameters
        self.spoofing_strategies = {
            'conservative': {'max_distance': 0.005, 'believability_threshold': 0.8},
            'moderate': {'max_distance': 0.01, 'believability_threshold': 0.6},
            'aggressive': {'max_distance': 0.02, 'believability_threshold': 0.4},
            'extreme': {'max_distance': 0.05, 'believability_threshold': 0.2}
        }
        
    def generate_intelligent_location(self, user_id: str, real_location: Dict, 
                                    context: Dict) -> Dict:
        """Generate highly believable fake location using AI"""
        
        # Initialize user pattern if not exists
        if user_id not in self.user_patterns:
            self.user_patterns[user_id] = self._initialize_user_pattern()
        
        # Extract context information
        current_time = datetime.now()
        hour = current_time.hour
        day_of_week = current_time.weekday()
        threat_level = context.get('threat_level', 'MEDIUM')
        activity_context = context.get('activity', 'general')
        
        # Select spoofing strategy based on threat level
        strategy = self._select_spoofing_strategy(threat_level)
        
        # Generate candidate locations
        candidates = self._generate_location_candidates(
            real_location, hour, day_of_week, activity_context, strategy
        )
        
        # Score candidates for believability
        scored_candidates = self._score_location_believability(
            candidates, user_id, real_location, context
        )
        
        # Select best candidate
        selected_location = self._select_optimal_location(scored_candidates, strategy)
        
        # Add realistic movement and noise
        final_location = self._add_realistic_movement(selected_location, user_id)
        
        # Update user patterns
        self._update_user_patterns(user_id, final_location, context)
        
        # Store in history
        self._store_location_history(user_id, real_location, final_location, context)
        
        return final_location
    
    def _initialize_user_pattern(self) -> Dict:
        """Initialize comprehensive user behavior pattern"""
        return {
            'preferred_categories': ['academic', 'dining'],
            'time_preferences': {hour: [] for hour in range(24)},
            'day_preferences': {day: [] for day in range(7)},
            'movement_patterns': {
                'avg_speed': random.uniform(0.0005, 0.002),  # degrees per minute
                'max_jump_distance': random.uniform(0.01, 0.03),
                'consistency_factor': random.uniform(0.6, 0.9)
            },
            'activity_preferences': {
                'study': ['academic'],
                'eat': ['dining'],
                'exercise': ['recreation'],
                'social': ['dining', 'recreation'],
                'rest': ['residential']
            },
            'believability_history': [],
            'last_locations': [],
            'risk_tolerance': random.uniform(0.3, 0.8)
        }
    
    def _select_spoofing_strategy(self, threat_level: str) -> Dict:
        """Select spoofing strategy based on threat level"""
        strategy_map = {
            'LOW': 'conservative',
            'MEDIUM': 'moderate',
            'HIGH': 'aggressive',
            'CRITICAL': 'extreme'
        }
        
        strategy_name = strategy_map.get(threat_level, 'moderate')
        return self.spoofing_strategies[strategy_name]
    
    def _generate_location_candidates(self, real_location: Dict, hour: int, 
                                    day_of_week: int, activity: str, 
                                    strategy: Dict) -> List[Dict]:
        """Generate multiple candidate locations"""
        candidates = []
        
        # Time-based filtering
        available_locations = self._filter_locations_by_time(hour)
        
        # Activity-based filtering
        if activity != 'general':
            available_locations = self._filter_locations_by_activity(
                available_locations, activity
            )
        
        # Generate candidates from different categories
        for category, locations in available_locations.items():
            for loc_name, loc_data in locations.items():
                candidate = self._create_location_candidate(
                    loc_name, loc_data, category, real_location, strategy
                )
                if candidate:
                    candidates.append(candidate)
        
        # Add some random variations
        candidates.extend(self._generate_random_candidates(real_location, strategy))
        
        return candidates
    
    def _filter_locations_by_time(self, hour: int) -> Dict:
        """Filter locations based on operating hours"""
        available = {}
        
        for category, locations in self.campus_locations.items():
            available[category] = {}
            for name, data in locations.items():
                start_hour, end_hour = data['hours']
                if start_hour <= hour <= end_hour or data['hours'] == (0, 24):
                    available[category][name] = data
        
        return available
    
    def _filter_locations_by_activity(self, locations: Dict, activity: str) -> Dict:
        """Filter locations based on activity context"""
        activity_mapping = {
            'study': ['academic'],
            'eat': ['dining'],
            'exercise': ['recreation'],
            'social': ['dining', 'recreation', 'services'],
            'sleep': ['residential'],
            'work': ['academic', 'services']
        }
        
        relevant_categories = activity_mapping.get(activity, list(locations.keys()))
        
        filtered = {}
        for category in relevant_categories:
            if category in locations:
                filtered[category] = locations[category]
        
        return filtered
    
    def _create_location_candidate(self, name: str, data: Dict, category: str,
                                 real_location: Dict, strategy: Dict) -> Optional[Dict]:
        """Create a location candidate with metadata"""
        
        # Check distance constraint
        distance = geodesic(
            (real_location['lat'], real_location['lng']),
            (data['lat'], data['lng'])
        ).kilometers
        
        if distance > strategy['max_distance'] * 111:  # Convert degrees to km roughly
            return None
        
        # Add random offset within location radius
        offset_lat = random.uniform(-data['radius'], data['radius'])
        offset_lng = random.uniform(-data['radius'], data['radius'])
        
        candidate = {
            'lat': data['lat'] + offset_lat,
            'lng': data['lng'] + offset_lng,
            'name': name,
            'category': category,
            'base_location': data,
            'distance_from_real': distance,
            'believability_score': 0.0,
            'context_score': 0.0,
            'timestamp': datetime.now().isoformat()
        }
        
        return candidate
    
    def _generate_random_candidates(self, real_location: Dict, strategy: Dict) -> List[Dict]:
        """Generate random location candidates for diversity"""
        candidates = []
        
        for _ in range(3):  # Generate 3 random candidates
            # Random direction and distance
            angle = random.uniform(0, 2 * math.pi)
            distance = random.uniform(0.001, strategy['max_distance'])
            
            lat_offset = distance * math.cos(angle)
            lng_offset = distance * math.sin(angle)
            
            candidate = {
                'lat': real_location['lat'] + lat_offset,
                'lng': real_location['lng'] + lng_offset,
                'name': f"random_location_{random.randint(1000, 9999)}",
                'category': 'random',
                'distance_from_real': distance * 111,  # Convert to km
                'believability_score': 0.0,
                'context_score': 0.0,
                'timestamp': datetime.now().isoformat()
            }
            candidates.append(candidate)
        
        return candidates
    
    def _score_location_believability(self, candidates: List[Dict], user_id: str,
                                    real_location: Dict, context: Dict) -> List[Dict]:
        """Score candidates for believability using multiple factors"""
        
        user_pattern = self.user_patterns[user_id]
        current_hour = datetime.now().hour
        
        for candidate in candidates:
            score = 0.0
            
            # Category preference score
            if candidate['category'] in user_pattern['preferred_categories']:
                score += 0.3
            
            # Time appropriateness score
            if candidate['category'] == 'academic' and 8 <= current_hour <= 22:
                score += 0.2
            elif candidate['category'] == 'dining' and (7 <= current_hour <= 9 or 11 <= current_hour <= 14 or 17 <= current_hour <= 20):
                score += 0.25
            elif candidate['category'] == 'recreation' and (6 <= current_hour <= 10 or 16 <= current_hour <= 22):
                score += 0.2
            
            # Distance reasonableness (closer is more believable for routine)
            distance_score = max(0, 1 - (candidate['distance_from_real'] / 2.0))
            score += distance_score * 0.2
            
            # Historical pattern matching
            history_score = self._calculate_history_score(user_id, candidate)
            score += history_score * 0.15
            
            # Context appropriateness
            context_score = self._calculate_context_score(candidate, context)
            score += context_score * 0.15
            
            candidate['believability_score'] = min(1.0, score)
        
        return sorted(candidates, key=lambda x: x['believability_score'], reverse=True)
    
    def _calculate_history_score(self, user_id: str, candidate: Dict) -> float:
        """Calculate score based on user's location history"""
        if user_id not in self.location_history:
            return 0.5  # Neutral score for new users
        
        history = self.location_history[user_id]
        if not history:
            return 0.5
        
        # Check if user has been to similar locations
        similar_locations = 0
        for past_location in history[-10:]:  # Check last 10 locations
            if past_location.get('category') == candidate['category']:
                similar_locations += 1
        
        return min(1.0, similar_locations / 5.0)  # Normalize to 0-1
    
    def _calculate_context_score(self, candidate: Dict, context: Dict) -> float:
        """Calculate context appropriateness score"""
        score = 0.5  # Base score
        
        activity = context.get('activity', 'general')
        threat_level = context.get('threat_level', 'MEDIUM')
        
        # Activity matching
        activity_category_map = {
            'study': 'academic',
            'eat': 'dining',
            'exercise': 'recreation',
            'social': ['dining', 'recreation']
        }
        
        if activity in activity_category_map:
            expected_categories = activity_category_map[activity]
            if isinstance(expected_categories, str):
                expected_categories = [expected_categories]
            
            if candidate['category'] in expected_categories:
                score += 0.3
        
        # Threat level adjustment
        if threat_level == 'HIGH' and candidate['category'] == 'residential':
            score -= 0.2  # Avoid residential areas when threat is high
        
        return max(0.0, min(1.0, score))
    
    def _select_optimal_location(self, scored_candidates: List[Dict], 
                               strategy: Dict) -> Dict:
        """Select the optimal location based on strategy and scores"""
        
        # Filter candidates by believability threshold
        viable_candidates = [
            c for c in scored_candidates 
            if c['believability_score'] >= strategy['believability_threshold']
        ]
        
        if not viable_candidates:
            # If no candidates meet threshold, take the best available
            viable_candidates = scored_candidates[:3]
        
        # Add some randomness to avoid predictability
        if len(viable_candidates) > 1:
            # Weighted random selection favoring higher scores
            weights = [c['believability_score'] for c in viable_candidates]
            selected = random.choices(viable_candidates, weights=weights, k=1)[0]
        else:
            selected = viable_candidates[0]
        
        return selected
    
    def _add_realistic_movement(self, location: Dict, user_id: str) -> Dict:
        """Add realistic movement patterns and GPS noise"""
        
        user_pattern = self.user_patterns[user_id]
        movement = user_pattern['movement_patterns']
        
        # Add GPS drift simulation
        drift_lat = random.gauss(0, 0.00005)  # ~5m standard deviation
        drift_lng = random.gauss(0, 0.00005)
        
        # Add movement-based offset
        movement_lat = random.uniform(-movement['avg_speed'], movement['avg_speed'])
        movement_lng = random.uniform(-movement['avg_speed'], movement['avg_speed'])
        
        final_location = location.copy()
        final_location['lat'] += drift_lat + movement_lat
        final_location['lng'] += drift_lng + movement_lng
        
        # Add metadata
        final_location.update({
            'accuracy': random.randint(3, 15),  # GPS accuracy in meters
            'altitude': random.randint(0, 100),  # Altitude in meters
            'speed': random.uniform(0, 2),  # Speed in m/s
            'bearing': random.randint(0, 360),  # Direction
            'spoofing_confidence': location['believability_score'],
            'generation_method': 'intelligent_ai'
        })
        
        return final_location
    
    def _update_user_patterns(self, user_id: str, location: Dict, context: Dict):
        """Update user behavior patterns based on generated location"""
        
        pattern = self.user_patterns[user_id]
        current_hour = datetime.now().hour
        current_day = datetime.now().weekday()
        
        # Update time preferences
        if location['category'] not in pattern['time_preferences'][current_hour]:
            pattern['time_preferences'][current_hour].append(location['category'])
        
        # Update day preferences
        if location['category'] not in pattern['day_preferences'][current_day]:
            pattern['day_preferences'][current_day].append(location['category'])
        
        # Update category preferences
        if location['category'] not in pattern['preferred_categories']:
            pattern['preferred_categories'].append(location['category'])
        
        # Limit list sizes to prevent memory bloat
        pattern['preferred_categories'] = pattern['preferred_categories'][-10:]
        
    def _store_location_history(self, user_id: str, real_location: Dict, 
                              fake_location: Dict, context: Dict):
        """Store location history for pattern learning"""
        
        if user_id not in self.location_history:
            self.location_history[user_id] = []
        
        history_entry = {
            'timestamp': datetime.now().isoformat(),
            'real_location': real_location,
            'fake_location': fake_location,
            'context': context,
            'believability_score': fake_location.get('believability_score', 0.0)
        }
        
        self.location_history[user_id].append(history_entry)
        
        # Keep only last 100 entries per user
        self.location_history[user_id] = self.location_history[user_id][-100:]
    
    def create_location_trail(self, user_id: str, start_location: Dict, 
                            duration_hours: int, context: Dict) -> List[Dict]:
        """Create a believable location trail over time"""
        
        trail = []
        current_location = start_location
        start_time = datetime.now()
        
        # Generate locations every 15 minutes
        intervals = duration_hours * 4
        
        for i in range(intervals):
            current_time = start_time + timedelta(minutes=i * 15)
            
            # Update context with current time
            time_context = context.copy()
            time_context['current_time'] = current_time.isoformat()
            
            # Generate next location
            next_location = self.generate_intelligent_location(
                user_id, current_location, time_context
            )
            
            next_location['timestamp'] = current_time.isoformat()
            trail.append(next_location)
            
            # Update current location for next iteration
            current_location = {
                'lat': next_location['lat'],
                'lng': next_location['lng']
            }
        
        return trail
    
    def analyze_spoofing_effectiveness(self, user_id: str) -> Dict:
        """Analyze the effectiveness of location spoofing for a user"""
        
        if user_id not in self.location_history:
            return {'error': 'No history available for user'}
        
        history = self.location_history[user_id]
        
        analysis = {
            'total_spoofed_locations': len(history),
            'average_believability': np.mean([h['believability_score'] for h in history]),
            'category_distribution': {},
            'distance_analysis': {},
            'temporal_patterns': {},
            'effectiveness_score': 0.0
        }
        
        # Category distribution
        categories = [h['fake_location']['category'] for h in history]
        for category in set(categories):
            analysis['category_distribution'][category] = categories.count(category)
        
        # Distance analysis
        distances = []
        for h in history:
            real = h['real_location']
            fake = h['fake_location']
            distance = geodesic((real['lat'], real['lng']), (fake['lat'], fake['lng'])).kilometers
            distances.append(distance)
        
        analysis['distance_analysis'] = {
            'average_distance_km': np.mean(distances),
            'max_distance_km': np.max(distances),
            'min_distance_km': np.min(distances),
            'std_distance_km': np.std(distances)
        }
        
        # Calculate overall effectiveness
        analysis['effectiveness_score'] = min(1.0, analysis['average_believability'] * 
                                            (1 - analysis['distance_analysis']['std_distance_km'] / 10))
        
        return analysis
    
    def save_user_patterns(self, filepath: str = 'models/location_spoofer_patterns.pkl'):
        """Save user patterns and history"""
        data = {
            'user_patterns': self.user_patterns,
            'location_history': self.location_history
        }
        joblib.dump(data, filepath)
        logging.info(f"Location spoofer patterns saved to {filepath}")
    
    def load_user_patterns(self, filepath: str = 'models/location_spoofer_patterns.pkl'):
        """Load user patterns and history"""
        try:
            data = joblib.load(filepath)
            self.user_patterns = data.get('user_patterns', {})
            self.location_history = data.get('location_history', {})
            logging.info(f"Location spoofer patterns loaded from {filepath}")
        except FileNotFoundError:
            logging.warning("No saved patterns found, starting fresh")
