"""
Simple Price Prediction API Routes
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/test")
async def test_prediction_endpoint():
    """Test endpoint"""
    return {"message": "Prediction API is working"}

@router.post("/predict")
async def predict_stock_price_simple(request: Dict[Any, Any]):
    """
    Simple prediction endpoint for testing
    """
    try:
        ticker = request.get("ticker", "UNKNOWN")
        horizon = request.get("horizon", 7)
        
        # Mock prediction response
        from datetime import datetime, timedelta
        
        future_dates = []
        current_date = datetime.now()
        for i in range(horizon):
            current_date += timedelta(days=1)
            if current_date.weekday() < 5:  # Skip weekends
                future_dates.append(current_date)
        
        # Simple mock predictions
        base_price = 2500.0  # Mock base price
        predictions = []
        
        for i, date in enumerate(future_dates[:horizon]):
            predicted_price = base_price + (i * 10)  # Simple trend
            predictions.append({
                "date": date.isoformat(),
                "predicted_price": predicted_price,
                "confidence_lower": predicted_price * 0.95,
                "confidence_upper": predicted_price * 1.05
            })
        
        return {
            "ticker": ticker,
            "horizon_days": horizon,
            "predictions": predictions,
            "model_metrics": {
                "method": "Mock Prediction",
                "accuracy": "N/A"
            },
            "last_actual_price": base_price
        }
        
    except Exception as e:
        logger.error(f"Error in prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))