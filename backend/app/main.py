from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.config import settings
from backend.app.database.connection import engine, Base
from backend.app.api.upload import router as upload_router
from backend.app.api.summarize import router as summarize_router
from backend.app.api.contributions import router as contributions_router
from backend.app.api.questions import router as questions_router
from backend.app.api.qa import router as qa_router
from backend.app.api.prompts import router as prompts_router
from backend.app.utils.logging import logger

# Create SQLite database tables if they do not exist
try:
    logger.info("Initializing SQLite database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully.")
except Exception as e:
    logger.error(f"Error creating database tables: {e}")

app = FastAPI(
    title="AI-Based Research Paper Summarizer & QA API",
    description="FastAPI Backend for Uploading PDFs, NLP Preprocessing, Section Detection, and Google Gemini API Summaries/QA.",
    version="1.0.0"
)

# CORS configurations - Allow local React development server to call APIs
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For local setup, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount all API routers
app.include_router(upload_router)
app.include_router(summarize_router)
app.include_router(contributions_router)
app.include_router(questions_router)
app.include_router(qa_router)
app.include_router(prompts_router)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "system": "AI-Based Research Paper Summarization and Question Answering System"
    }
