from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from backend.api.resumes import router as resumes_router
from backend.api.jobs import router as jobs_router
from backend.api.resume_tailoring import router as tailoring_router
from backend.core.database import seed_default_user
from backend.core.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="ResumeForge AI - Resume Intelligence Engine",
    description="Production-grade AI resume parser, chunker, embedder, and vector indexer",
    version="1.0.0"
)

# CORS configurations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In development, allow all origins. Can be restricted in production.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API v1 Routing
api_router = APIRouter(prefix="/api/v1")
api_router.include_router(resumes_router)
api_router.include_router(jobs_router)
api_router.include_router(tailoring_router)
app.include_router(api_router)

@app.on_event("startup")
async def on_startup():
    logger.info("Initializing ResumeForge AI Backend Services...")
    # Seed default user
    seed_default_user()
    logger.info("Backend services started successfully.")

@app.get("/")
def read_root():
    return {"message": "Welcome to ResumeForge AI Resume Intelligence Engine API"}
