# PPT Maker

A FastAPI-based service that generates PowerPoint presentations from markdown content using AI agents.

## Features

- Transform markdown content into structured slide presentations
- AI-powered content organization and layout design
- Automatic background image generation
- Customizable themes (corporate, creative, minimalist)
- Support for multiple slide types (title, bullets, two-column, conclusion)

## Quick Start

### Prerequisites

- Python 3.10+
- LLM service (e.g., GLM-4 compatible API)
- Image generation service

### Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
```

### Configuration

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Required environment variables:

| Variable | Description |
|----------|-------------|
| `LLM_BASE_URL` | LLM API endpoint |
| `LLM_API_KEY` | API key for LLM service |
| `LLM_MODEL` | Model name (e.g., glm-4) |
| `IMAGE_GEN_URL` | Image generation service URL |
| `FILE_SERVICE_URL` | File upload service URL |

### Running

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API documentation available at `http://localhost:8000/docs`

## API Endpoints

### POST /generate

Generate a PowerPoint presentation from markdown.

```json
{
  "topic": "Project Overview",
  "markdown_content": "# Introduction\n\n- Point 1\n- Point 2",
  "slide_count": 5,
  "theme": {
    "primary_color": "#1E3A5F",
    "style": "corporate"
  }
}
```

### GET /health

Check service health status.

## Development

### Linting

```bash
ruff check .
ruff format .
```

### Testing

```bash
pytest
pytest --cov=app --cov-report=term-missing
```

### Type Checking

```bash
mypy app/ --ignore-missing-imports
```

## Project Structure

```
app/
├── main.py              # FastAPI application
├── config.py            # Configuration settings
├── agents/              # AI agents
│   ├── content_agent.py # Content transformation
│   ├── layout_agent.py  # Layout design
│   └── executor_agent.py# Pipeline orchestration
├── models/              # Pydantic models
├── services/            # External service clients
└── templates/           # Prompt templates
```
