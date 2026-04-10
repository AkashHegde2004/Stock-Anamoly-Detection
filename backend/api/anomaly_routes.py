"""
Anomaly Detection API Routes
Handles hybrid anomaly detection and analysis
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Dict, Optional
import pandas as pd
import numpy as np
from datetime import datetime
import logging

from services.data_fetcher import StockDataFetcher
from services.technical_indicators import TechnicalIndicatorService
from services.anomaly_detection import HybridAnomalyDetector
from schemas.stock_schemas import (
    AnomalyDetectionRequest, AnomalyDetectionResponse, Anomaly
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
data_fetcher = StockDataFetcher()
technical_service = TechnicalIndicatorService()

# Global detector cache (in production, use Redis or similar)
detector_cache = {}

@router.post("/detect", response_model=AnomalyDetectionResponse)
async def detect_anomalies(
    request: AnomalyDetectionRequest,
    background_tasks: BackgroundTasks
):
    """
    Detect anomalies using hybrid approach
    
    This endpoint combines LSTM Autoencoder, Isolation Forest, and statistical methods
    to detect various types of market anomalies with high accuracy.
    """
    try:
        logger.info(f"Starting anomaly detection for {request.ticker}")
        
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
                detail="Insufficient data for anomaly detection (minimum 100 data points required)"
            )
        
        # Add technical indicators for better detection
        basic_indicators = ['sma_20', 'sma_50', 'rsi', 'macd', 'bollinger_bands']
        df_with_indicators = technical_service.calculate_indicators(df, basic_indicators)
        
        # Get or create detector
        detector_key = f"{request.ticker}_{len(df)}"
        
        if detector_key not in detector_cache:
            logger.info("Training new hybrid anomaly detector...")
            anomaly_detector = HybridAnomalyDetector()
            
            # Train the detector
            training_results = anomaly_detector.train(
                df_with_indicators,
                lstm_epochs=30,  # Reduced for faster training
                lstm_batch_size=16
            )
            
            detector_cache[detector_key] = {
                'detector': anomaly_detector,
                'training_results': training_results,
                'trained_on': datetime.now()
            }
            
            # Limit cache size
            if len(detector_cache) > 5:
                oldest_key = min(detector_cache.keys(), 
                               key=lambda k: detector_cache[k]['trained_on'])
                del detector_cache[oldest_key]
        
        else:
            logger.info("Using cached anomaly detector")
            anomaly_detector = detector_cache[detector_key]['detector']
        
        # Detect anomalies
        anomalies = anomaly_detector.detect_anomalies(
            df_with_indicators,
            sensitivity=request.sensitivity,
            methods=request.methods
        )
        
        # Generate detection summary
        detection_summary = anomaly_detector.get_detection_summary(anomalies)
        
        # Helper to safely convert float values — returns None for NaN/Infinity
        def safe_float(val):
            try:
                f = float(val)
                if pd.isna(f) or not np.isfinite(f):
                    return None
                return f
            except (TypeError, ValueError):
                return None

        # Prepare historical data for chart
        historical_data = []
        for idx, row in df.iterrows():
            historical_data.append({
                'date': idx.strftime('%Y-%m-%d'),
                'open': safe_float(row.get('Open')),
                'high': safe_float(row.get('High')),
                'low': safe_float(row.get('Low')),
                'close': safe_float(row.get('Close')),
                'volume': int(row['Volume']) if pd.notna(row.get('Volume')) else None
            })
        
        # Sanitize anomalies
        for anomaly in anomalies:
            anomaly.severity_score = safe_float(anomaly.severity_score)
            anomaly.confidence = safe_float(anomaly.confidence)
            if anomaly.supporting_indicators:
                for k, v in anomaly.supporting_indicators.items():
                    if isinstance(v, (float, int, np.floating, np.integer)):
                        anomaly.supporting_indicators[k] = safe_float(v)

        response = AnomalyDetectionResponse(
            ticker=request.ticker,
            total_anomalies=len(anomalies),
            anomalies=anomalies,
            detection_summary=detection_summary,
            historical_data=historical_data
        )
        
        logger.info(f"Successfully detected {len(anomalies)} anomalies for {request.ticker}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error detecting anomalies: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to detect anomalies: {str(e)}")

@router.get("/methods")
async def get_detection_methods():
    """Get available anomaly detection methods and their descriptions"""
    try:
        methods = {
            "lstm_autoencoder": {
                "name": "LSTM Autoencoder",
                "description": "Deep learning approach using reconstruction error to identify anomalous patterns",
                "type": "Deep Learning",
                "strengths": ["Captures complex temporal patterns", "Good for sequence anomalies"],
                "use_cases": ["Price pattern anomalies", "Volume sequence irregularities"]
            },
            "isolation_forest": {
                "name": "Isolation Forest",
                "description": "Ensemble method that isolates anomalies using random partitioning",
                "type": "Classical ML",
                "strengths": ["Fast training", "Good for multivariate data", "No assumptions about data distribution"],
                "use_cases": ["Multivariate anomalies", "Feature combination outliers"]
            },
            "statistical": {
                "name": "Statistical Methods",
                "description": "Traditional statistical approaches including volatility spikes and volume shocks",
                "type": "Statistical",
                "strengths": ["Interpretable", "Fast computation", "Domain knowledge based"],
                "use_cases": ["Volatility spikes", "Volume shocks", "Price gaps"]
            }
        }
        
        return {
            "methods": methods,
            "hybrid_approach": {
                "description": "Combines all methods using weighted fusion for improved accuracy",
                "benefits": ["Higher detection accuracy", "Reduced false positives", "Multiple perspectives"]
            },
            "recommended_combination": ["lstm_autoencoder", "isolation_forest", "statistical"]
        }
        
    except Exception as e:
        logger.error(f"Error getting detection methods: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get detection methods")

@router.get("/types")
async def get_anomaly_types():
    """Get available anomaly types and their characteristics"""
    try:
        anomaly_types = {
            "price_spike": {
                "name": "Price Spike",
                "description": "Sudden upward price movement significantly above normal range",
                "characteristics": ["Sharp price increase", "Often accompanied by high volume", "May indicate positive news or buying pressure"],
                "typical_causes": ["Positive earnings surprise", "Merger announcement", "Sector rotation"]
            },
            "price_crash": {
                "name": "Price Crash",
                "description": "Sudden downward price movement significantly below normal range",
                "characteristics": ["Sharp price decrease", "High volume selling", "May indicate negative sentiment"],
                "typical_causes": ["Negative news", "Earnings miss", "Market panic"]
            },
            "high_volatility": {
                "name": "High Volatility",
                "description": "Period of unusually high price fluctuations",
                "characteristics": ["Increased price swings", "Higher than normal standard deviation", "Market uncertainty"],
                "typical_causes": ["Earnings season", "Economic announcements", "Market stress"]
            },
            "volume_shock": {
                "name": "Volume Shock",
                "description": "Unusual trading volume significantly different from historical patterns",
                "characteristics": ["Abnormal trading activity", "May precede price movements", "Indicates institutional activity"],
                "typical_causes": ["Block trades", "News events", "Algorithmic trading"]
            },
            "trend_breakout": {
                "name": "Trend Breakout",
                "description": "Price breaking above established resistance levels",
                "characteristics": ["Price above moving averages", "Momentum shift", "Potential trend change"],
                "typical_causes": ["Technical breakout", "Fundamental improvement", "Market sentiment shift"]
            },
            "trend_breakdown": {
                "name": "Trend Breakdown",
                "description": "Price breaking below established support levels",
                "characteristics": ["Price below moving averages", "Negative momentum", "Potential trend reversal"],
                "typical_causes": ["Technical breakdown", "Fundamental deterioration", "Selling pressure"]
            }
        }
        
        return {
            "anomaly_types": anomaly_types,
            "classification_approach": "Hybrid system analyzes price, volume, and technical patterns to categorize anomalies",
            "severity_scoring": "Anomalies are scored from 0.0 to 1.0 based on deviation magnitude and confidence"
        }
        
    except Exception as e:
        logger.error(f"Error getting anomaly types: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get anomaly types")

@router.get("/explain/{ticker}")
async def explain_anomaly(
    ticker: str,
    anomaly_date: str,
    start_date: str,
    end_date: str
):
    """
    Get detailed explanation for a specific anomaly
    
    Provides context and analysis for why a particular date was flagged as anomalous.
    """
    try:
        # Parse dates
        anomaly_datetime = datetime.fromisoformat(anomaly_date)
        start_datetime = datetime.fromisoformat(start_date)
        end_datetime = datetime.fromisoformat(end_date)
        
        # Fetch data
        df = data_fetcher.fetch_stock_data(ticker, start_datetime, end_datetime)
        
        if df is None or df.empty:
            raise HTTPException(status_code=404, detail="No data found for the specified period")
        
        # Find the anomaly date in the data
        anomaly_idx = None
        for idx, date in enumerate(df.index):
            if date.date() == anomaly_datetime.date():
                anomaly_idx = idx
                break
        
        if anomaly_idx is None:
            raise HTTPException(status_code=404, detail="Anomaly date not found in data")
        
        # Get context around the anomaly
        context_start = max(0, anomaly_idx - 10)
        context_end = min(len(df), anomaly_idx + 10)
        context_df = df.iloc[context_start:context_end]
        
        # Calculate relevant metrics
        anomaly_row = df.iloc[anomaly_idx]
        prev_row = df.iloc[anomaly_idx - 1] if anomaly_idx > 0 else anomaly_row
        
        price_change = (anomaly_row['Close'] - prev_row['Close']) / prev_row['Close'] * 100
        volume_change = (anomaly_row['Volume'] - prev_row['Volume']) / prev_row['Volume'] * 100 if prev_row['Volume'] > 0 else 0
        
        # Calculate volatility context
        returns = df['Close'].pct_change()
        rolling_vol = returns.rolling(20).std()
        current_vol = abs(returns.iloc[anomaly_idx])
        avg_vol = rolling_vol.iloc[anomaly_idx] if anomaly_idx >= 20 else returns.std()
        
        explanation = {
            "ticker": ticker,
            "anomaly_date": anomaly_date,
            "price_data": {
                "open": float(anomaly_row['Open']),
                "high": float(anomaly_row['High']),
                "low": float(anomaly_row['Low']),
                "close": float(anomaly_row['Close']),
                "volume": int(anomaly_row['Volume']),
                "price_change_percent": float(price_change),
                "volume_change_percent": float(volume_change)
            },
            "volatility_analysis": {
                "daily_return": float(current_vol),
                "average_volatility": float(avg_vol),
                "volatility_ratio": float(current_vol / avg_vol) if avg_vol > 0 else 0,
                "high_low_range_percent": float((anomaly_row['High'] - anomaly_row['Low']) / anomaly_row['Close'] * 100)
            },
            "context": {
                "days_analyzed": len(context_df),
                "period_high": float(context_df['High'].max()),
                "period_low": float(context_df['Low'].min()),
                "average_volume": float(context_df['Volume'].mean())
            },
            "interpretation": {
                "significance": "High" if abs(price_change) > 5 or abs(volume_change) > 200 else "Moderate" if abs(price_change) > 2 or abs(volume_change) > 100 else "Low",
                "likely_cause": "Volume shock" if abs(volume_change) > 200 else "Price volatility" if abs(price_change) > 5 else "Normal market movement",
                "investor_attention": "High attention warranted" if abs(price_change) > 5 and abs(volume_change) > 100 else "Monitor closely" if abs(price_change) > 2 else "Normal monitoring"
            }
        }
        
        return explanation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error explaining anomaly: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to explain anomaly: {str(e)}")

@router.get("/summary/{ticker}")
async def get_anomaly_summary(
    ticker: str,
    days: int = 30
):
    """
    Get anomaly summary for recent period
    
    Provides a quick overview of anomalous activity for the specified stock
    over the recent period.
    """
    try:
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - pd.Timedelta(days=days)
        
        # Fetch data
        df = data_fetcher.fetch_stock_data(ticker, start_date, end_date)
        
        if df is None or df.empty:
            raise HTTPException(status_code=404, detail=f"No recent data found for {ticker}")
        
        # Quick anomaly detection using statistical methods only
        returns = df['Close'].pct_change().dropna()
        volume_changes = df['Volume'].pct_change().dropna()
        
        # Define thresholds
        price_threshold = returns.std() * 2  # 2 standard deviations
        volume_threshold = volume_changes.std() * 2
        
        # Find anomalies
        price_anomalies = returns[abs(returns) > price_threshold]
        volume_anomalies = volume_changes[abs(volume_changes) > volume_threshold]
        
        # Calculate summary statistics
        summary = {
            "ticker": ticker,
            "analysis_period": {
                "days": days,
                "start_date": start_date.date().isoformat(),
                "end_date": end_date.date().isoformat(),
                "total_trading_days": len(df)
            },
            "price_anomalies": {
                "count": len(price_anomalies),
                "dates": [date.date().isoformat() for date in price_anomalies.index],
                "max_spike": float(price_anomalies.max()) if len(price_anomalies) > 0 else 0.0,
                "max_drop": float(price_anomalies.min()) if len(price_anomalies) > 0 else 0.0
            },
            "volume_anomalies": {
                "count": len(volume_anomalies),
                "dates": [date.date().isoformat() for date in volume_anomalies.index],
                "max_surge": float(volume_anomalies.max()) if len(volume_anomalies) > 0 else 0.0
            },
            "overall_statistics": {
                "average_daily_return": float(returns.mean()),
                "volatility": float(returns.std()),
                "max_daily_gain": float(returns.max()),
                "max_daily_loss": float(returns.min()),
                "total_return": float((df['Close'].iloc[-1] / df['Close'].iloc[0] - 1) * 100)
            },
            "anomaly_frequency": {
                "price_anomaly_rate": float(len(price_anomalies) / len(returns)) if len(returns) > 0 else 0.0,
                "volume_anomaly_rate": float(len(volume_anomalies) / len(volume_changes)) if len(volume_changes) > 0 else 0.0
            }
        }
        
        return summary
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating anomaly summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate anomaly summary: {str(e)}")

@router.delete("/cache")
async def clear_detector_cache():
    """Clear the anomaly detector cache"""
    try:
        global detector_cache
        cache_size = len(detector_cache)
        detector_cache.clear()
        
        return {
            "message": "Detector cache cleared successfully",
            "cleared_models": cache_size
        }
        
    except Exception as e:
        logger.error(f"Error clearing cache: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to clear cache")