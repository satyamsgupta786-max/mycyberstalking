import sqlite3
import json
import hashlib
from typing import Dict, List, Optional
import os

class DatabaseManager:
    def __init__(self, db_path: str = "demo_app.db"):
        self.db_path = db_path
        self._init_db()
        self._migrate_db()

    def _hash_password(self, password: str) -> str:
        """Hash a password for secure storage"""
        return hashlib.sha256(password.encode()).hexdigest()

    def _init_db(self):
        """Initialize the database with necessary tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table with auth fields
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT UNIQUE,
                password_hash TEXT,
                email TEXT,
                name TEXT NOT NULL,
                profile TEXT,
                current_threat_level TEXT,
                privacy_score REAL,
                security_question TEXT,
                security_answer_hash TEXT,
                role TEXT DEFAULT 'user',
                additional_data TEXT
            )
        ''')
        
        conn.commit()
        conn.close()

    def _migrate_db(self):
        """Handle schema migrations for existing databases"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if new columns exist
        cursor.execute("PRAGMA table_info(users)")
        columns = [row[1] for row in cursor.fetchall()]
        
        new_columns = [
            ("username", "TEXT UNIQUE"),
            ("password_hash", "TEXT"),
            ("email", "TEXT"),
            ("security_question", "TEXT"),
            ("security_answer_hash", "TEXT"),
            ("role", "TEXT DEFAULT 'user'")
        ]
        
        for col_name, col_type in new_columns:
            if col_name not in columns:
                try:
                    cursor.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}")
                except sqlite3.OperationalError as e:
                    # Ignore if column already exists despite PRAGMA (unlikely but safe)
                    pass
        
        conn.commit()
        conn.close()

    def get_all_users(self) -> Dict[str, Dict]:
        """Retrieve all users as a dictionary keyed by user_id"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users")
        rows = cursor.fetchall()
        
        users = {}
        for row in rows:
            user_data = dict(row)
            # Parse additional JSON data if present
            if user_data.get('additional_data'):
                try:
                    additional = json.loads(user_data['additional_data'])
                    user_data.update(additional)
                except:
                    pass
            del user_data['additional_data']
            users[user_data['id']] = user_data
            
        conn.close()
        return users

    def add_user(self, user_id: str, user_data: Dict):
        """Add or update a user (Admin/Internal use)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Extract core fields
        name = user_data.get('name', '')
        username = user_data.get('username')
        password = user_data.get('password')
        password_hash = self._hash_password(password) if password else user_data.get('password_hash')
        email = user_data.get('email', '')
        profile = user_data.get('profile', '')
        threat_level = user_data.get('current_threat_level', 'LOW')
        privacy_score = user_data.get('privacy_score', 0.0)
        security_q = user_data.get('security_question', '')
        security_a = user_data.get('security_answer', '')
        security_a_hash = self._hash_password(security_a) if security_a else user_data.get('security_answer_hash')
        role = user_data.get('role', 'user')
        
        # Store everything else in additional_data
        core_keys = {
            'name', 'username', 'password', 'password_hash', 'email', 
            'profile', 'current_threat_level', 'privacy_score', 
            'security_question', 'security_answer', 'security_answer_hash',
            'role'
        }
        additional_data = {k: v for k, v in user_data.items() if k not in core_keys}
        
        cursor.execute('''
            INSERT OR REPLACE INTO users (
                id, username, password_hash, email, name, profile, 
                current_threat_level, privacy_score, security_question, 
                security_answer_hash, role, additional_data
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id, username, password_hash, email, name, profile, 
            threat_level, privacy_score, security_q, security_a_hash, 
            role, json.dumps(additional_data)
        ))
        
        conn.commit()
        conn.close()

    def register_user(self, username, password, email, name, profile, security_q, security_a) -> bool:
        """Register a new user account"""
        # Check if username already exists
        if self.get_user_by_username(username):
            return False
            
        user_id = f"user_{hashlib.md5(username.encode()).hexdigest()[:8]}"
        user_data = {
            'username': username,
            'password': password,
            'email': email,
            'name': name,
            'profile': profile,
            'security_question': security_q,
            'security_answer': security_a
        }
        try:
            self.add_user(user_id, user_data)
            return True
        except sqlite3.IntegrityError:
            return False

    def authenticate(self, username, password) -> Optional[Dict]:
        """Verify username and password"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        password_hash = self._hash_password(password)
        cursor.execute("SELECT * FROM users WHERE username = ? AND password_hash = ?", (username, password_hash))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return self.get_user(row['id'])
        return None

    def get_user_by_username(self, username) -> Optional[Dict]:
        """Get user by username for password recovery"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return self.get_user(row['id'])
        return None

    def reset_password(self, username, security_answer, new_password) -> bool:
        """Reset password if security answer matches"""
        user = self.get_user_by_username(username)
        if not user:
            return False
        
        security_a_hash = self._hash_password(security_answer)
        
        # We need the original hash from the DB, not the one in the returned dict (which might be missing if not loaded correctly)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT security_answer_hash FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        
        if row and row[0] == security_a_hash:
            new_hash = self._hash_password(new_password)
            cursor.execute("UPDATE users SET password_hash = ? WHERE username = ?", (new_hash, username))
            conn.commit()
            conn.close()
            return True
            
        conn.close()
        return False

    def get_user(self, user_id: str) -> Optional[Dict]:
        """Get a specific user by ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            user_data = dict(row)
            if user_data.get('additional_data'):
                try:
                    additional = json.loads(user_data['additional_data'])
                    user_data.update(additional)
                except:
                    pass
            del user_data['additional_data']
            return user_data
        return None

    def seed_demo_data(self):
        """Seed the database with initial demo users if empty"""
        users = self.get_all_users()
        
        # Check if we need to seed because DB is empty
        if not users or len(users) <= 0:
            demo_users = {
                'alex001': {
                    'username': 'alex',
                    'password': 'password123',
                    'email': 'alex@example.com',
                    'name': 'Alex Chen',
                    'profile': 'Computer Science Student',
                    'current_threat_level': 'MEDIUM',
                    'privacy_score': 0.75,
                    'security_question': 'Your first pet name?',
                    'security_answer': 'buddy',
                    'role': 'user'
                }
            }
            for uname, data in demo_users.items():
                user_id = f"user_{hashlib.md5(data['username'].encode()).hexdigest()[:8]}"
                self.add_user(user_id, data)

        # Always ensure at least one admin exists
        admin_exists = any(u.get('role') == 'admin' for u in self.get_all_users().values())
        if not admin_exists:
            admin_data = {
                'username': 'admin',
                'password': 'adminpassword',
                'email': 'admin@system.com',
                'name': 'System Administrator',
                'profile': 'System Admin',
                'current_threat_level': 'LOW',
                'privacy_score': 1.0,
                'security_question': 'Master Key?',
                'security_answer': 'admin123',
                'role': 'admin'
            }
            user_id = f"user_{hashlib.md5(admin_data['username'].encode()).hexdigest()[:8]}"
            self.add_user(user_id, admin_data)
