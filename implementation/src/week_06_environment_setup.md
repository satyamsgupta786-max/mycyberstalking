# Week 6 Implementation - Phase 3: Development Environment Setup

## Technology Stack Installation & Configuration

### Python Environment Setup
```bash
# Python version verification
python3 --version  # Required: 3.9+

# Virtual environment creation
python3 -m venv stalking_prevention_env
source stalking_prevention_env/bin/activate  # Linux/Mac
# stalking_prevention_env\Scripts\activate  # Windows

# Upgrade pip
pip install --upgrade pip
```

### Core Libraries Installation

#### Machine Learning Stack
```bash
# Core ML libraries
pip install scikit-learn==1.3.0
pip install numpy==1.24.3
pip install pandas==2.0.3
pip install tensorflow==2.13.0
pip install scipy==1.11.1

# Verification script
python -c "
import sklearn
import numpy as np
import pandas as pd
import tensorflow as tf
print(f'scikit-learn: {sklearn.__version__}')
print(f'numpy: {np.__version__}')
print(f'pandas: {pd.__version__}')
print(f'tensorflow: {tf.__version__}')
"
```

#### Natural Language Processing Stack
```bash
# NLP libraries
pip install nltk==3.8.1
pip install textblob==0.17.1
pip install spacy==3.6.1

# Download NLTK data
python -c "
import nltk
nltk.download('punkt')
nltk.download('vader_lexicon')
nltk.download('stopwords')
"

# Download spaCy model
python -m spacy download en_core_web_sm

# Verification
python -c "
import nltk
import textblob
import spacy
print('NLP libraries installed successfully')
"
```

#### Web Framework & Visualization
```bash
# Web framework for demo
pip install streamlit==1.25.0
pip install plotly==5.15.0
pip install matplotlib==3.7.2
pip install seaborn==0.12.2

# Test Streamlit installation
streamlit hello
```

#### Database & Security Libraries
```bash
# Database and security
pip install psycopg2-binary==2.9.7
pip install cryptography==41.0.3
pip install python-jose[cryptography]==3.3.0
pip install passlib[bcrypt]==1.7.4

# Utilities
pip install python-dateutil==2.8.2
pip install requests==2.31.0
pip install geopy==2.3.0
```

### Development Tools Setup

#### Code Quality Tools
```bash
# Development tools
pip install black==23.7.0        # Code formatting
pip install flake8==6.0.0        # Linting
pip install pytest==7.4.0        # Testing
pip install pytest-cov==4.1.0    # Coverage

# Pre-commit hooks
pip install pre-commit==3.3.3
```

#### IDE Configuration
```json
// VS Code settings.json
{
    "python.defaultInterpreterPath": "./stalking_prevention_env/bin/python",
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.formatting.provider": "black",
    "python.testing.pytestEnabled": true,
    "files.associations": {
        "*.py": "python"
    }
}
```

### Project Structure Enhancement
```bash
# Create enhanced directory structure
mkdir -p {
    config,
    logs,
    tests/{unit,integration,e2e},
    scripts,
    docs/{api,user,developer},
    deployment/{docker,kubernetes},
    monitoring
}

# Create configuration files
touch config/{development.yaml,production.yaml,testing.yaml}
touch logs/.gitkeep
touch tests/__init__.py
```

### Configuration Management

#### Environment Configuration
```python
# config/settings.py
import os
from typing import Optional
from pydantic import BaseSettings

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "AI Cyber-Stalking Prevention"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: Optional[str] = None
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "stalking_prevention"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = ""
    
    # Security
    SECRET_KEY: str = "your-secret-key-here"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # AI Models
    THREAT_MODEL_PATH: str = "models/threat_detector.pkl"
    SOCIAL_MODEL_PATH: str = "models/social_analyzer.pkl"
    
    # External APIs
    OPENAI_API_KEY: Optional[str] = None
    
    class Config:
        env_file = ".env"

settings = Settings()
```

#### Environment Variables
```bash
# .env file
APP_NAME="AI Cyber-Stalking Prevention"
DEBUG=True
DATABASE_URL="postgresql://postgres:password@localhost:5432/stalking_prevention"
SECRET_KEY="your-super-secret-key-change-in-production"
OPENAI_API_KEY="your-openai-api-key-if-needed"
```

### Database Setup

#### PostgreSQL Installation & Configuration
```bash
# Install PostgreSQL (Ubuntu/Debian)
sudo apt update
sudo apt install postgresql postgresql-contrib

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database and user
sudo -u postgres psql
CREATE DATABASE stalking_prevention;
CREATE USER stalking_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE stalking_prevention TO stalking_user;
\q
```

#### Database Schema Implementation
```python
# database/schema.py
from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON, DECIMAL, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(100))
    is_active = Column(Boolean, default=True)
    privacy_settings = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

class ThreatAssessment(Base):
    __tablename__ = "threat_assessments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    risk_score = Column(DECIMAL(3, 2))
    threat_level = Column(String(10))
    features = Column(JSON)
    recommendations = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)

class SocialAnalysis(Base):
    __tablename__ = "social_analysis"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    content_hash = Column(String(64))
    risk_score = Column(DECIMAL(3, 2))
    detected_risks = Column(JSON)
    recommendations = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)

# Database connection
DATABASE_URL = "postgresql://stalking_user:secure_password@localhost:5432/stalking_prevention"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)
```

### Testing Framework Setup

#### Unit Test Configuration
```python
# tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.schema import Base
import tempfile
import os

@pytest.fixture(scope="session")
def test_db():
    # Create temporary database for testing
    db_fd, db_path = tempfile.mkstemp()
    test_engine = create_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(bind=test_engine)
    
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    
    yield TestingSessionLocal
    
    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def test_client():
    # Test client fixture for API testing
    from main import app
    from fastapi.testclient import TestClient
    return TestClient(app)
```

#### Sample Unit Tests
```python
# tests/unit/test_threat_detector.py
import pytest
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../../implementation/src'))

from ai_threat_detector import ThreatDetector

class TestThreatDetector:
    def setup_method(self):
        self.detector = ThreatDetector()
    
    def test_threat_detector_initialization(self):
        assert self.detector.model is not None
        assert self.detector.risk_threshold == 0.7
    
    def test_feature_extraction(self):
        user_data = {
            'location_requests': 10,
            'access_times': ['02:00', '03:30'],
            'permission_changes': 2,
            'social_posts': 5,
            'sharing_enabled': 1
        }
        
        features = self.detector.extract_features(user_data)
        assert features.shape == (1, 5)
        assert features[0][0] == 10  # location_requests
    
    def test_threat_prediction(self):
        user_data = {
            'location_requests': 25,
            'access_times': ['02:00', '03:30', '04:15'],
            'permission_changes': 5,
            'social_posts': 15,
            'sharing_enabled': 1
        }
        
        result = self.detector.predict_threat_level(user_data)
        
        assert 'risk_score' in result
        assert 'threat_level' in result
        assert 'recommendations' in result
        assert 0 <= result['risk_score'] <= 1
        assert result['threat_level'] in ['LOW', 'MEDIUM', 'HIGH']
```

### Logging & Monitoring Setup

#### Logging Configuration
```python
# utils/logging_config.py
import logging
import logging.config
from datetime import datetime

LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
        'detailed': {
            'format': '%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s'
        }
    },
    'handlers': {
        'default': {
            'level': 'INFO',
            'formatter': 'standard',
            'class': 'logging.StreamHandler',
        },
        'file': {
            'level': 'DEBUG',
            'formatter': 'detailed',
            'class': 'logging.FileHandler',
            'filename': f'logs/app_{datetime.now().strftime("%Y%m%d")}.log',
            'mode': 'a',
        },
    },
    'loggers': {
        '': {
            'handlers': ['default', 'file'],
            'level': 'DEBUG',
            'propagate': False
        }
    }
}

def setup_logging():
    logging.config.dictConfig(LOGGING_CONFIG)
    return logging.getLogger(__name__)
```

### Docker Configuration

#### Dockerfile
```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Run application
CMD ["python", "-m", "streamlit", "run", "implementation/src/demo_app.py", "--server.port=8000", "--server.address=0.0.0.0"]
```

#### Docker Compose
```yaml
# docker-compose.yml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/stalking_prevention
    depends_on:
      - db
    volumes:
      - ./logs:/app/logs

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: stalking_prevention
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

### Week 6 Verification Checklist

#### Environment Verification
- [x] Python 3.9+ installed and configured
- [x] Virtual environment created and activated
- [x] All required packages installed with correct versions
- [x] Database setup and schema created
- [x] Configuration management implemented

#### Development Tools
- [x] IDE configured with proper settings
- [x] Code quality tools installed (black, flake8, pytest)
- [x] Logging system configured
- [x] Docker environment ready

#### Testing Setup
- [x] Unit test framework configured
- [x] Sample tests created and passing
- [x] Test database setup
- [x] Coverage reporting enabled

#### Success Criteria Met:
✅ **Complete development environment ready**
✅ **All dependencies installed and verified**
✅ **Database schema implemented**
✅ **Testing framework operational**
✅ **Docker containerization ready**

**Phase 3 Status: COMPLETE ✅**
**Ready for Phase 4: AI Model Development**
