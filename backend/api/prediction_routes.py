"""
Price Prediction API Routes
Handles LSTM-based price prediction with user-selectable horizons
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import pandas as pd
import numpy as np
from datetime import datetime, date
import logging

from services.data_fetcher import StockDataFetcher
from services.technical_indicators import TechnicalIndicatorService
from services.prediction_service import PredictionService
from services.risk_analysis import RiskAnalysisService
from schemas.stock_schemas import (
    PredictionRequest, PredictionResponse, PredictionHorizon, RiskMetrics
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
try:
    data_fetcher = StockDataFetcher()
    technical_service = TechnicalIndicatorService()
    prediction_service = PredictionService()
    risk_service = RiskAnalysisService()
    logger.info("Services initialized successfully")
except Exception as e:
    logger.error(f"Error initializing services: {e}")
    # Create dummy services for now
    data_fetcher = None
    technical_service = None
    prediction_service = None
    risk_service = None

@router.post("/predict", response_model=PredictionResponse)
async def predict_stock_price(request: PredictionRequest):
    """
    Predict future stock prices using LSTM model
    
    This endpoint trains an LSTM model on historical data and generates
    predictions for the specified horizon with confidence bands.
    """
    try:
        logger.info(f"Starting price prediction for {request.ticker} with {request.horizon}-day horizon")
        
        # Fetch stock data
        df = data_fetcher.fetch_stock_data(
            ticker=request.ticker,
            start_date=datetime.combine(request.start_date, datetime.min.time()),
            end_date=datetime.combine(request.end_date, datetime.min.time())
        )
        
        if df is None or df.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No data found for {request.ticker} in the specified date range"
            )
        
        if len(df) < 100:
            raise HTTPException(
                status_code=400,
                detail="Insufficient data for prediction (minimum 100 data points required)"
            )
        
        # Add technical indicators for better prediction
        basic_indicators = ['sma_20', 'sma_50', 'ema_12', 'rsi', 'macd']
        df_with_indicators = technical_service.calculate_indicators(df, basic_indicators)
        
        # Generate predictions
        prediction_response = prediction_service.predict_prices(
            df=df_with_indicators,
            ticker=request.ticker,
            horizon=request.horizon.value,
            include_confidence_bands=request.include_confidence_bands,
            retrain_model=False  # Use cached model if available
        )
        
        # Helper to safely convert float values — returns None for NaN/Infinity
        def safe_float(val):
            try:
                f = float(val)
                if pd.isna(f) or not np.isfinite(f):
                    return None
                return f
            except (TypeError, ValueError):
                return None

        # Sanitize predictions
        for pred in prediction_response.predictions:
            pred.predicted_price = safe_float(pred.predicted_price)
            pred.confidence_lower = safe_float(pred.confidence_lower)
            pred.confidence_upper = safe_float(pred.confidence_upper)
        
        prediction_response.last_actual_price = safe_float(prediction_response.last_actual_price)

        t_upper = request.ticker.upper()
        quote_currency = (
            "INR" if t_upper.endswith(".NS") or t_upper.endswith(".BO") else "USD"
        )
        prediction_response = prediction_response.model_copy(update={"currency": quote_currency})
        
        # Sanitize metrics
        if prediction_response.model_metrics:
            for k, v in prediction_response.model_metrics.items():
                if isinstance(v, (float, int, np.floating, np.integer)):
                    prediction_response.model_metrics[k] = safe_float(v)

        logger.info(f"Successfully generated predictions for {request.ticker}")
        return prediction_response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in price prediction: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error during prediction: {str(e)}"
        )

@router.get("/horizons")
async def get_available_horizons():
    """
    Get available prediction horizons
    
    Returns the list of supported prediction horizons with descriptions.
    """
    try:
        horizons = [
            {
                "value": 1,
                "label": "1 Day",
                "description": "Next trading day prediction"
            },
            {
                "value": 7,
                "label": "1 Week",
                "description": "7 days ahead prediction"
            },
            {
                "value": 14,
                "label": "2 Weeks",
                "description": "14 days ahead prediction"
            },
            {
                "value": 30,
                "label": "1 Month",
                "description": "30 days ahead prediction"
            }
        ]
        
        return {
            "horizons": horizons,
            "default_horizon": 7,
            "max_horizon": 30
        }
        
    except Exception as e:
        logger.error(f"Error getting horizons: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )

@router.get("/model-info/{ticker}")
async def get_model_info(ticker: str):
    """
    Get information about the prediction model for a specific ticker
    
    Returns model performance metrics and training information.
    """
    try:
        model_info = prediction_service.get_model_info(ticker)
        
        if not model_info:
            return {
                "ticker": ticker,
                "model_trained": False,
                "message": "No trained model found for this ticker"
            }
        
        return {
            "ticker": ticker,
            "model_trained": True,
            "model_info": model_info
        }
        
    except Exception as e:
        logger.error(f"Error getting model info: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )