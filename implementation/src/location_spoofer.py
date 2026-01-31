"""
Intelligent Location Spoofer
AI-powered location obfuscation and fake location generation
"""

import random
import math
import json
from datetime import datetime, timedelta
import numpy as np

class LocationSpoofer:
    def __init__(self):
        self.campus_locations = {
            'library': {'lat': 40.7589, 'lng': -73.9851, 'radius': 0.002},
            'cafeteria': {'lat': 40.7591, 'lng': -73.9849, 'radius': 0.001},
            'gym': {'lat': 40.7587, 'lng': -73.9853, 'radius': 0.0015},
            'study_hall': {'lat': 40.7593, 'lng': -73.9847, 'radius': 0.001},
            'computer_lab': {'lat': 40.7585, 'lng': -73.9855, 'radius': 0.001}
        }
        self.user_patterns = {}
        
    def generate_believable_location(self, user_id, real_location, time_context):
        """Generate AI-powered believable fake location"""
        current_hour = datetime.now().hour
        day_of_week = datetime.now().weekday()
        
        # Learn from user patterns
        if user_id not in self.user_patterns:
            self.user_patterns[user_id] = self._initialize_user_pattern()
        
        # Context-aware location selection
        fake_location = self._select_contextual_location(
            real_location, current_hour, day_of_week, time_context
        )
        
        # Add realistic movement patterns
        fake_location = self._add_movement_noise(fake_location)
        
        # Update user patterns for learning
        self._update_user_patterns(user_id, fake_location, current_hour)
        
        return fake_location
    
    def _initialize_user_pattern(self):
        """Initialize user behavior pattern"""
        return {
            'preferred_locations': list(self.campus_locations.keys()),
            'time_preferences': {hour: random.choice(list(self.campus_locations.keys())) 
                               for hour in range(24)},
            'movement_speed': random.uniform(0.0005, 0.002),  # degrees per minute
            'consistency_factor': random.uniform(0.6, 0.9)
        }
    
    def _select_contextual_location(self, real_location, hour, day, context):
        """Select fake location based on context and AI learning"""
        
        # Time-based location selection
        if 8 <= hour <= 10:  # Morning classes
            candidates = ['library', 'study_hall', 'computer_lab']
        elif 11 <= hour <= 14:  # Lunch time
            candidates = ['cafeteria', 'library']
        elif 15 <= hour <= 18:  # Afternoon activities
            candidates = ['gym', 'library', 'study_hall']
        elif 19 <= hour <= 22:  # Evening study
            candidates = ['library', 'study_hall']
        else:  # Late night/early morning
            candidates = ['library']  # 24/7 library
        
        # Weekend adjustments
        if day >= 5:  # Weekend
            candidates = ['gym', 'library', 'cafeteria']
        
        # Select location with some randomness
        selected = random.choice(candidates)
        base_location = self.campus_locations[selected]
        
        # Add random offset within location radius
        offset_lat = random.uniform(-base_location['radius'], base_location['radius'])
        offset_lng = random.uniform(-base_location['radius'], base_location['radius'])
        
        return {
            'lat': base_location['lat'] + offset_lat,
            'lng': base_location['lng'] + offset_lng,
            'location_name': selected,
            'accuracy': random.randint(10, 50),  # meters
            'timestamp': datetime.now().isoformat()
        }
    
    def _add_movement_noise(self, location):
        """Add realistic movement patterns to fake location"""
        # Simulate natural GPS drift
        drift_lat = random.uniform(-0.0001, 0.0001)
        drift_lng = random.uniform(-0.0001, 0.0001)
        
        location['lat'] += drift_lat
        location['lng'] += drift_lng
        
        return location
    
    def _update_user_patterns(self, user_id, location, hour):
        """Update user behavior patterns for better AI learning"""
        pattern = self.user_patterns[user_id]
        
        # Update time preferences
        pattern['time_preferences'][hour] = location['location_name']
        
        # Update preferred locations based on frequency
        if location['location_name'] not in pattern['preferred_locations']:
            pattern['preferred_locations'].append(location['location_name'])
    
    def create_location_trail(self, user_id, start_time, duration_hours):
        """Create believable location trail over time"""
        trail = []
        current_time = start_time
        end_time = start_time + timedelta(hours=duration_hours)
        
        # Generate location every 15 minutes
        while current_time < end_time:
            fake_location = self.generate_believable_location(
                user_id, None, {'time': current_time}
            )
            fake_location['timestamp'] = current_time.isoformat()
            trail.append(fake_location)
            
            current_time += timedelta(minutes=15)
        
        return trail
    
    def obfuscate_real_location(self, real_location, obfuscation_level='medium'):
        """Obfuscate real location with varying levels of privacy"""
        levels = {
            'low': 0.001,     # ~100m radius
            'medium': 0.005,  # ~500m radius
            'high': 0.01,     # ~1km radius
            'extreme': 0.05   # ~5km radius
        }
        
        radius = levels.get(obfuscation_level, levels['medium'])
        
        # Generate random point within circle
        angle = random.uniform(0, 2 * math.pi)
        distance = random.uniform(0, radius)
        
        obfuscated = {
            'lat': real_location['lat'] + distance * math.cos(angle),
            'lng': real_location['lng'] + distance * math.sin(angle),
            'accuracy': random.randint(50, 200),
            'obfuscation_level': obfuscation_level,
            'timestamp': datetime.now().isoformat()
        }
        
        return obfuscated
    
    def detect_location_clustering(self, location_history):
        """Detect if fake locations are creating suspicious patterns"""
        if len(location_history) < 10:
            return False
        
        # Check for too much clustering
        recent_locations = location_history[-10:]
        lat_variance = np.var([loc['lat'] for loc in recent_locations])
        lng_variance = np.var([loc['lng'] for loc in recent_locations])
        
        # If variance is too low, locations are too clustered
        return lat_variance < 0.000001 and lng_variance < 0.000001
