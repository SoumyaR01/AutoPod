# AI News Podcast Agent 🎙️

A comprehensive voice-activated AI assistant that researches the latest AI news and generates professional audio podcasts using open-source models.

## Features ✨

- **Automated News Research**: Searches for latest AI news from trusted sources
- **Financial Integration**: Fetches real-time stock data for mentioned companies
- **Structured Reports**: Generates markdown reports with citations
- **Podcast Generation**: Creates conversational podcasts with multiple speakers
- **Text-to-Speech**: Converts scripts to natural-sounding audio
- **Domain Filtering**: Ensures news comes from quality sources
- **Callback System**: Transparent, auditable agent behavior
- **Multi-Agent Architecture**: Coordinator-dispatcher pattern

## Architecture 🏗️

```
┌─────────────────────────────────────────┐
│         Web Interface (FastAPI)         │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│       Coordinator Agent (Ollama)        │
├─────────────────────────────────────────┤
│  - Workflow Orchestration               │
│  - State Management                     │
│  - Callback System                      │
└────────┬────────────────────────────────┘
         │
    ┌────┴────┬────────┬────────┬─────────┐
    │         │        │        │         │
┌───▼───┐ ┌──▼──┐ ┌───▼───┐ ┌──▼───┐ ┌──▼───┐
│Search │ │Stock│ │ File  │ │ TTS  │ │ LLM  │
│ Tool  │ │ API │ │ Tool  │ │ Tool │ │ Tool │
└───────┘ └─────┘ └───────┘ └──────┘ └──────┘
```

## Prerequisites 📋

### 1. Install Ollama

```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.com/install.sh | sh

# Windows
# Download from https://ollama.com/download
```

### 2. Pull Required Models

```bash
# Recommended: Llama 3.2 (fast and efficient)
ollama pull llama3.2:latest

# Alternative options:
ollama pull mistral:latest
ollama pull mixtral:latest
ollama pull llama3.1:latest
```

### 3. System Requirements

- Python 3.9+
- 8GB RAM minimum (16GB recommended)
- 10GB disk space for models
- Internet connection for news search

## Installation 🚀

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/ai-news-podcast.git
cd ai-news-podcast
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Activate
# Linux/macOS:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your settings
nano .env
```

**.env configuration:**

```env
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:latest

# Application Settings
DEBUG=False
LOG_LEVEL=INFO

# Web Server
HOST=0.0.0.0
PORT=8000

# TTS Settings
TTS_MODEL=tts_models/en/ljspeech/tacotron2-DDC
```

### 5. Verify Ollama is Running

```bash
# Start Ollama service
ollama serve

# In another terminal, verify
curl http://localhost:11434/api/tags
```

## Usage 💡

### Method 1: Command Line Interface

```bash
# Run the main script
python main.py
```

This will:

1. Search for latest AI news
2. Fetch financial data
3. Generate markdown report
4. Create podcast script
5. Generate audio file

**Output:**

- `outputs/reports/ai_research_report.md`
- `outputs/podcasts/ai_today_podcast.wav`

### Method 2: Web Interface

```bash
# Start the web server
python -m src.web.app

# Or use uvicorn directly
uvicorn src.web.app:app --reload --host 0.0.0.0 --port 8000
```

Open browser: `http://localhost:8000`

### Method 3: API Usage

```python
import asyncio
from src.agents.coordinator import CoordinatorAgent

async def main():
    coordinator = CoordinatorAgent()
    response = await coordinator.execute(
        "Find latest AI news for tech companies"
    )
  
    if response.success:
        print(f"Report: {response.data['report_file']}")
        print(f"Audio: {response.data['audio_file']}")

asyncio.run(main())
```

## Project Structure 

```
ai_news_podcast/
├── config/
│   ├── __init__.py
│   └── settings.py          # Configuration management
├── src/
│   ├── agents/
│   │   ├── base_agent.py    # Base agent class
│   │   ├── coordinator.py   # Main coordinator
│   │   └── news_researcher.py
│   ├── tools/
│   │   ├── search_tool.py   # DuckDuckGo search
│   │   ├── financial_tool.py # yfinance integration
│   │   ├── file_tool.py     # File operations
│   │   └── tts_tool.py      # Text-to-speech
│   ├── callbacks/
│   │   └── domain_filter.py # Domain filtering callbacks
│   ├── models/
│   │   ├── schemas.py       # Pydantic models
│   │   └── llm_wrapper.py   # Ollama wrapper
│   ├── utils/
│   │   └── logger.py        # Logging setup
│   └── web/
│       └── app.py           # FastAPI application
├── outputs/
│   ├── reports/             # Generated markdown reports
│   └── podcasts/            # Generated audio files
├── tests/
├── main.py                  # CLI entry point
├── requirements.txt
└── README.md
```

## Configuration 

### Model Selection

Edit `config/settings.py`:

```python
# Fast model for development
OLLAMA_MODEL = "llama3.2:latest"

# Larger model for better quality
OLLAMA_MODEL = "llama3.1:70b"

# Alternative models
OLLAMA_MODEL = "mistral:latest"
OLLAMA_MODEL = "mixtral:8x7b"
```

### Domain Filtering

Configure allowed/blocked news sources:

```python
WHITELIST_DOMAINS = [
    "techcrunch.com",
    "venturebeat.com",
    "theverge.com",
    "arstechnica.com"
]

BLOCKED_DOMAINS = [
    "wikipedia.org",
    "reddit.com",
    "youtube.com"
]
```

### TTS Configuration

Choose your TTS model:

```python
# Fast, good quality
TTS_MODEL = "tts_models/en/ljspeech/tacotron2-DDC"

# Better quality, slower
TTS_MODEL = "tts_models/en/ljspeech/glow-tts"

# Multi-speaker
TTS_MODEL = "tts_models/en/vctk/vits"
```

## API Endpoints 

### Research Workflow

```bash
POST /api/research
Content-Type: application/json

{
    "query": "Latest AI developments",
    "max_results": 5
}
```

### Download Report

```bash
GET /download/report
```

### Download Audio

```bash
GET /download/audio
```

### Health Check

```bash
GET /health
```

## Advanced Features 🔧

### Custom Callbacks

Add your own callbacks:

```python
from src.callbacks.domain_filter import CallbackManager

class CustomCallback:
    def before_tool(self, tool_name, args, context):
        # Your logic here
        return args
  
    def after_tool(self, tool_name, args, result, context):
        # Your logic here
        return result

callback_manager = CallbackManager()
callback_manager.add_before_callback(CustomCallback())
```

### Custom Tools

Create custom tools:

```python
from src.agents.base_agent import Tool

async def my_custom_tool(param1: str) -> dict:
    """Your custom tool logic."""
    return {"result": "success"}

custom_tool = Tool(
    name="custom_tool",
    description="My custom tool",
    function=my_custom_tool
)
```

## Troubleshooting 

### Ollama Not Running

```bash
# Start Ollama
ollama serve

# Check if running
curl http://localhost:11434/api/tags
```

### Model Not Found

```bash
# List installed models
ollama list

# Pull missing model
ollama pull llama3.2:latest
```

### Audio Generation Fails

```bash
# Install audio dependencies
# Ubuntu/Debian:
sudo apt-get install libsndfile1

# macOS:
brew install libsndfile

# Reinstall TTS
pip install --upgrade TTS
```

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Performance Optimization 

### Model Selection

| Model        | Speed    | Quality    | RAM   |
| ------------ | -------- | ---------- | ----- |
| llama3.2:1b  | ⚡⚡⚡⚡ | ⭐⭐⭐     | 2GB   |
| llama3.2:3b  | ⚡⚡⚡   | ⭐⭐⭐⭐   | 4GB   |
| mistral:7b   | ⚡⚡     | ⭐⭐⭐⭐   | 8GB   |
| mixtral:8x7b | ⚡       | ⭐⭐⭐⭐⭐ | 16GB+ |

### Caching

Financial data is cached for 5 minutes by default. Adjust in `settings.py`:

```python
FINANCIAL_CACHE_TTL = 300  # seconds
```

## Testing 

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_agents.py
```

## Deployment 

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run application
CMD ["python", "-m", "src.web.app"]
```

### Production Settings

```bash
# Use production server
pip install gunicorn

# Run with gunicorn
gunicorn src.web.app:app -w 4 -k uvicorn.workers.UvicornWorker
```

## Contributing 

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License 📄

MIT License - see LICENSE file

## Acknowledgments 🙏

- Ollama for local LLM inference
- Coqui TTS for text-to-speech
- yfinance for financial data
- DuckDuckGo for search API
- FastAPI for web framework

## Support 💬

- Issues: GitHub Issues
- Discussions: GitHub Discussions
- Email: support@example.com

---

**Built with ❤️ using open-source AI models**
