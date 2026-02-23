# PPT Maker - Agent Development Guide

## Project Overview

A FastAPI-based service that generates PowerPoint presentations from markdown content using AI agents. The application orchestrates multiple AI agents (content, layout) to transform markdown into structured slide content, generate background images, and build PPTX files.

## Build/Lint/Test Commands

### Setup
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### Running the Application
```bash
# Development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# With Docker services (requires docker-compose)
docker-compose up -d  # Start LLM service
uvicorn app.main:app --reload
```

### Linting and Formatting
```bash
# Run ruff linter
ruff check .

# Run ruff formatter
ruff format .

# Run both (fix issues automatically)
ruff check . --fix && ruff format .
```

### Testing
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_content_agent.py

# Run single test function
pytest tests/test_content_agent.py::test_generate_slides -v

# Run with coverage
pytest --cov=app --cov-report=term-missing
```

### Type Checking
```bash
# Install mypy if not present
pip install mypy

# Run type checker
mypy app/ --ignore-missing-imports
```

## Code Style Guidelines

### Imports

Group imports in this order, separated by blank lines:
1. Standard library (alphabetically)
2. Third-party packages (alphabetically)
3. Local imports (alphabetically)

```python
# Standard library
import asyncio
import hashlib
import json
import logging
from typing import Optional

# Third-party
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt

# Local imports
from app.config import settings
from app.models.slide_spec import SlideContent, LayoutSpec
from app.services.llm_client import llm_client
```

### Type Hints

- Use Python 3.10+ modern type syntax: `list[str]`, `dict[str, int]`, `Optional[str]`
- Always annotate function parameters and return types
- Use Pydantic models for structured data validation

```python
# Good
def generate_slides(
    self,
    topic: str,
    markdown_content: str,
    slide_count: int,
    images: Optional[list[str]] = None,
) -> list[SlideContent]:
    ...

# Avoid
def generate_slides(self, topic, markdown_content, slide_count, images=None):
    ...
```

### Naming Conventions

| Type | Convention | Example |
|------|------------|---------|
| Modules | snake_case | `content_agent.py` |
| Classes | PascalCase | `ContentAgent`, `LayoutSpec` |
| Functions/Methods | snake_case | `generate_slides()`, `_parse_response()` |
| Variables | snake_case | `slide_count`, `background_prompt` |
| Constants | UPPER_SNAKE | `CONTENT_SYSTEM_PROMPT`, `BACKGROUND_TEMPLATES` |
| Private methods | _leading_underscore | `_build_user_prompt()` |
| Instance attributes | snake_case | `self.client`, `self.model` |

### Pydantic Models

- Use Pydantic v2 syntax with `Field()` for descriptions and defaults
- Use `BaseModel` for data classes and `str, Enum` for enums

```python
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class SlideType(str, Enum):
    TITLE = "title"
    CONTENT_BULLETS = "content_bullets"

class SlideContent(BaseModel):
    slide_number: int
    slide_type: SlideType
    title: str
    subtitle: Optional[str] = None
    bullets: Optional[list[str]] = None
```

### Error Handling

- Use specific exception types
- Include context in error messages
- Use tenacity for retry logic on external calls
- Log errors with `exc_info=True` for stack traces

```python
# Retry with tenacity
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    reraise=True,
)
async def generate_image(self, prompt: str) -> Optional[bytes]:
    ...

# Error handling with logging
try:
    result = await some_operation()
except Exception as e:
    logger.error(f"Operation failed: {e}", exc_info=True)
    raise HTTPException(status_code=500, detail=str(e))
```

### Logging

- Create module-level loggers: `logger = logging.getLogger(__name__)`
- Use appropriate log levels: `info` for flow, `warning` for recoverable issues, `error` for failures
- Include relevant context in log messages

```python
import logging

logger = logging.getLogger(__name__)

logger.info(f"Generated {len(slides)} slide contents")
logger.warning(f"Background generation failed for slide {slide_num}: {result}")
logger.error(f"Failed to generate background: {e}")
```

### Singleton Pattern

Use module-level singletons for service clients and agents:

```python
class LLMClient:
    def __init__(self):
        self.client = OpenAI(...)
        self.model = settings.LLM_MODEL

# Module-level singleton
llm_client = LLMClient()
```

### Async Patterns

- Use `async/await` for I/O-bound operations (HTTP calls, file operations)
- Use `asyncio.gather()` for concurrent operations
- Use `httpx.AsyncClient` for async HTTP requests

```python
async def _generate_backgrounds(self, layouts: list[LayoutSpec]) -> dict[int, bytes]:
    tasks = [
        self._generate_single_background(layout.slide_number, layout.background_prompt)
        for layout in layouts
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    ...
```

### Formatting

- Maximum line length: 88 characters (ruff default)
- Use double quotes for strings
- No trailing whitespace
- Single blank line between methods, two between classes

### Configuration

- Use `pydantic-settings` with `BaseSettings` for configuration
- Store secrets in `.env` file (never commit)
- Use `Field()` for defaults and descriptions

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    LLM_BASE_URL: str = "http://localhost:8000/v1"
    MAX_RETRIES: int = 3

    class Config:
        env_file = ".env"

settings = Settings()
```

## Project Structure

```
app/
├── __init__.py
├── main.py              # FastAPI application entry point
├── config.py            # Settings and configuration
├── agents/              # AI agents for content processing
│   ├── content_agent.py # Transforms markdown to slide content
│   ├── layout_agent.py  # Designs visual layouts
│   └── executor_agent.py# Orchestrates the generation pipeline
├── models/              # Pydantic data models
│   ├── requests.py      # API request/response models
│   └── slide_spec.py    # Slide content and layout specifications
├── services/            # External service clients
│   ├── llm_client.py    # LLM API client
│   ├── image_client.py  # Image generation client
│   ├── file_client.py   # File upload service client
│   └── pptx_builder.py  # PowerPoint file builder
└── templates/           # Prompt templates
    └── background_prompts.py
```

## Dependencies

- **fastapi**: Web framework
- **uvicorn**: ASGI server
- **python-pptx**: PowerPoint generation
- **httpx**: Async HTTP client
- **openai**: LLM API client
- **pydantic**: Data validation
- **pydantic-settings**: Configuration management
- **tenacity**: Retry logic
- **python-multipart**: File upload support
- **python-dotenv**: Environment variable loading
