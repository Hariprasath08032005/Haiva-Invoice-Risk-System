import logging

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.v1.router import api_v1_router
from app.database.connection import get_db

logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI-Powered Invoice & Supplier Risk Verification System",
    description="Backend API for invoice verification, supplier risk assessment, and Haiva investigation coordination.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(api_v1_router, prefix="/api/v1")


@app.get("/", tags=["system"])
def read_root():
    """Root endpoint returning basic API metadata."""
    return {
        "service": "AI-Powered Invoice & Supplier Risk Verification System",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health", tags=["system"])
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/api/v1/database/health", tags=["database"])
def database_health_check(db: Session = Depends(get_db)):
    """Safely test the PostgreSQL database connection using SQLAlchemy."""
    try:
        db_name = db.execute(text("SELECT current_database()")).scalar_one()
        return {
            "status": "connected",
            "database": db_name,
        }
    except SQLAlchemyError as exc:
        logger.error("Database health check failed: %s", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection unavailable.",
        ) from exc
