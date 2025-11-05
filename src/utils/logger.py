import sys
from loguru import logger
from config.settings import settings


def setup_logging():
    """Configure logging for the application."""
    
    # Remove default handler
    logger.remove()
    
    # Console handler with colors
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.LOG_LEVEL,
        colorize=True
    )
    
    # File handler if configured
    if settings.LOG_FILE:
        logger.add(
            settings.LOG_FILE,
            rotation="10 MB",
            retention="1 week",
            compression="zip",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level=settings.LOG_LEVEL
        )
    
    logger.info("Logging configured")


# ============================================
# FILE: .env.example
# ============================================
"""
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:latest
OLLAMA_TIMEOUT=120

# Alternative Models (uncomment to use)
# OLLAMA_MODEL=mistral:latest
# OLLAMA_MODEL=mixtral:latest
# OLLAMA_MODEL=llama3.1:latest

# Application Settings
APP_NAME=AI News Podcast Agent
APP_VERSION=1.0.0
DEBUG=False

# Search Configuration
SEARCH_BACKEND=duckduckgo
MAX_SEARCH_RESULTS=10
SEARCH_REGION=us-en

# TTS Configuration
TTS_MODEL=tts_models/en/ljspeech/tacotron2-DDC
TTS_VOCODER=vocoder_models/en/ljspeech/hifigan_v2
TTS_SAMPLE_RATE=22050

# Web Server
HOST=0.0.0.0
PORT=8000
RELOAD=True

# Logging
LOG_LEVEL=INFO
# LOG_FILE=logs/app.log

# Domain Filtering (comma-separated)
BLOCKED_DOMAINS=wikipedia.org,reddit.com,youtube.com,medium.com
WHITELIST_DOMAINS=techcrunch.com,venturebeat.com,theverge.com,arstechnica.com

# Agent Configuration
MAX_RETRIES=3
RETRY_DELAY=2
AGENT_TIMEOUT=300

# Session Management
SESSION_TTL=3600
MAX_SESSIONS=100

# Financial Data
FINANCIAL_CACHE_TTL=300
"""


# ============================================
# FILE: .gitignore
# ============================================
"""
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/
.venv

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# Environment
.env
.env.local

# Outputs
outputs/
*.md
*.wav
*.mp3

# Logs
logs/
*.log

# Cache
.cache/
*.cache

# Testing
.pytest_cache/
.coverage
htmlcov/
.tox/

# OS
.DS_Store
Thumbs.db

# Models (if downloading locally)
models/
*.pth
*.bin
*.safetensors
"""


# ============================================
# FILE: src/utils/helpers.py
# ============================================
"""
Helper utilities.

from typing import Dict, List, Any
from datetime import datetime
import hashlib
import json


def generate_session_id() -> str:
    '''Generate a unique session ID.'''
    timestamp = datetime.now().isoformat()
    return hashlib.md5(timestamp.encode()).hexdigest()


def format_timestamp(dt: datetime = None) -> str:
    '''Format timestamp for display.'''
    dt = dt or datetime.now()
    return dt.strftime('%Y-%m-%d %H:%M:%S')


def truncate_text(text: str, max_length: int = 100) -> str:
    '''Truncate text to max length.'''
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + '...'


def clean_text(text: str) -> str:
    '''Clean text by removing extra whitespace.'''
    import re
    # Remove multiple spaces
    text = re.sub(r'\s+', ' ', text)
    # Remove leading/trailing whitespace
    text = text.strip()
    return text


def extract_domain(url: str) -> str:
    '''Extract domain from URL.'''
    from urllib.parse import urlparse
    try:
        parsed = urlparse(url)
        return parsed.netloc
    except:
        return ''


def safe_json_loads(json_str: str, default: Any = None) -> Any:
    '''Safely load JSON string.'''
    try:
        return json.loads(json_str)
    except:
        return default


def format_file_size(size_bytes: int) -> str:
    '''Format file size in human-readable format.'''
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f'{size_bytes:.2f} {unit}'
        size_bytes /= 1024.0
    return f'{size_bytes:.2f} TB'


def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    '''Merge two dictionaries.'''
    result = dict1.copy()
    result.update(dict2)
    return result


def chunk_list(lst: List, chunk_size: int) -> List[List]:
    '''Chunk a list into smaller lists.'''
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]
"""


# ============================================
# FILE: tests/conftest.py
# ============================================
"""
import pytest
from src.agents.coordinator import CoordinatorAgent


@pytest.fixture
async def coordinator():
    '''Fixture for coordinator agent.'''
    return CoordinatorAgent()


@pytest.fixture
def sample_news_data():
    '''Fixture for sample news data.'''
    return {
        'title': 'Test AI News',
        'url': 'https://techcrunch.com/test',
        'snippet': 'This is a test news article about AI.',
        'source': 'techcrunch.com'
    }


@pytest.fixture
def sample_financial_data():
    '''Fixture for sample financial data.'''
    return {
        'NVDA': '$950.00 (+1.5%)',
        'MSFT': '$420.00 (+0.8%)'
    }
"""


# ============================================
# FILE: tests/test_agents.py
# ============================================
"""
import pytest
from src.agents.coordinator import CoordinatorAgent


@pytest.mark.asyncio
async def test_coordinator_initialization():
    '''Test coordinator agent initialization.'''
    coordinator = CoordinatorAgent()
    assert coordinator is not None
    assert coordinator.name == 'coordinator_agent'


@pytest.mark.asyncio
async def test_coordinator_execute(coordinator):
    '''Test coordinator execution.'''
    response = await coordinator.execute('Test query')
    assert response is not None
    assert hasattr(response, 'success')
"""

print("✅ Complete project structure created!")
print("\n📁 Files created:")
print("  - src/utils/logger.py")
print("  - .env.example")
print("  - .gitignore")
print("  - src/utils/helpers.py")
print("  - tests/conftest.py")
print("  - tests/test_agents.py")