import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.agents.executor_agent import executor_agent
from app.models.requests import GenerateRequest, GenerateResponse, HealthResponse
from app.services.file_client import file_client
from app.services.image_client import image_client
from app.services.llm_client import llm_client

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting PPT Generator API...")
    yield
    logger.info("Shutting down PPT Generator API...")


app = FastAPI(
    title="PPT Generator API",
    description="Generate PowerPoint presentations from markdown content using AI",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    llm_ok = await llm_client.health_check()
    image_ok = await image_client.health_check()
    file_ok = await file_client.health_check()

    all_ok = llm_ok and image_ok and file_ok
    return HealthResponse(
        status="healthy" if all_ok else "degraded",
        llm_connected=llm_ok,
        image_gen_connected=image_ok,
    )


@app.post("/generate", response_model=GenerateResponse)
async def generate_presentation(request: GenerateRequest):
    try:
        result = await executor_agent.generate(request)
        return result
    except Exception as e:
        logger.error(f"Generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


@app.get("/")
async def root():
    return {"message": "PPT Generator API", "docs": "/docs"}
