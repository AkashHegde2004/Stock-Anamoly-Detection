"""
Intelligent Stock Market Anomaly Detection System
Main FastAPI application entry point

This system provides comprehensive stock market analysis including:
- Real-time data fetching from Yahoo Finance
- Hybrid anomaly detection using ML and statistical methods
- Technical analysis with user-selectable indicators
- LSTM-based price prediction
- LLM-powered investment insights
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import logging

from env_bootstrap import load_app_environment

# Load .env from cwd, repo root, and backend/ (see env_bootstrap.py)
load_app_environment()

# Import route modules
from api.stock_routes import router as stock_router
from api.anomaly_routes import router as anomaly_router
from api.prediction_routes import router as prediction_router
from api.llm_routes import router as llm_router
from api.risk_routes import router as risk_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Intelligent Stock Market Analysis System",
    description="AI-powered stock market anomaly detection and investment insight system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(stock_router, prefix="/api/stocks", tags=["Stock Data"])
app.include_router(anomaly_router, prefix="/api/anomalies", tags=["Anomaly Detection"])
app.include_router(prediction_router, prefix="/api/predictions", tags=["Price Prediction"])
app.include_router(llm_router, prefix="/api/llm", tags=["LLM Insights"])
app.include_router(risk_router, prefix="/api/risk", tags=["Risk Analysis"])

@app.get("/")
async def root():
    """Root endpoint providing system information"""
    return {
        "message": "Intelligent Stock Market Analysis System",
        "version": "1.0.0",
        "status": "active",
        "features": [
            "Real-time stock data fetching",
            "Hybrid anomaly detection",
            "Technical analysis",
            "Price prediction",
            "LLM-powered insights"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "System operational"}

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for better error responses"""
    logger.error(f"Global exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error occurred"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )