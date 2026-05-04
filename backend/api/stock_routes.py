"""
Stock Data API Routes
Handles stock data fetching, technical analysis, and basic information
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import pandas as pd
import numpy as np
from datetime import datetime, date
import logging

from services.data_fetcher import StockDataFetcher
from services.technical_indicators import TechnicalIndicatorService
from schemas.stock_schemas import (
    StockDataRequest, StockDataResponse, StockDataPoint, TechnicalIndicator
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
data_fetcher = StockDataFetcher()
technical_service = TechnicalIndicatorService()

@router.get("/popular")
async def get_popular_stocks():
    """Get list of popular Indian stocks for demo purposes"""
    try:
        popular_stocks = data_fetcher.get_popular_indian_stocks()
        return {
            "stocks": popular_stocks,
            "count": len(popular_stocks),
            "market": "Indian (NSE/BSE)"
        }
    except Exception as e:
        logger.error(f"Error getting popular stocks: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch popular stocks")

@router.get("/info/{ticker}")
async def get_stock_info(ticker: str):
    """Get basic information about a stock"""
    try:
        stock_info = data_fetcher.get_stock_info(ticker)
        
        if 'error' in stock_info:
            raise HTTPException(status_code=404, detail=f"Stock {ticker} not found")
        
        return stock_info
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting stock info for {ticker}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch stock information")

@router.get("/validate/{ticker}")
async def validate_ticker(ticker: str):
    """Validate if a ticker exists and has data"""
    try:
        is_valid = data_fetcher.validate_ticker_exists(ticker)
        return {
            "ticker": ticker,
            "valid": is_valid,
            "message": "Ticker is valid and has data" if is_valid else "Ticker not found or no data available"
        }
    except Exception as e:
        logger.error(f"Error validating ticker {ticker}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to validate ticker")

@router.get("/latest-price/{ticker}")
async def get_latest_price(ticker: str):
    """Get the latest price for a stock"""
    try:
        latest_price = data_fetcher.get_latest_price(ticker)
        
        if latest_price is None:
            raise HTTPException(status_code=404, detail=f"No recent price data found for {ticker}")
        
        return {
            "ticker": ticker,
            "latest_price": latest_price,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting latest price for {ticker}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch latest price")

@router.post("/data", response_model=StockDataResponse)
async def get_stock_data(request: StockDataRequest):
    """
    Fetch stock data with optional technical indicators
    
    This endpoint fetches historical stock data and calculates
    requested technical indicators dynamically.
    """
    try:
        logger.info(f"Fetching data for {request.ticker} from {request.start_date} to {request.end_date}")
        
        from datetime import timedelta
        import pandas as pd
        
        # Add 300 days padding to calculation start date so that long-term indicators (like SMA 200) 
        # have enough historical context to render beginning from the user's requested start date.
        fetch_start_date = request.start_date - timedelta(days=300)
        
        # Fetch stock data
        df = data_fetcher.fetch_stock_data(
            ticker=request.ticker,
            start_date=datetime.combine(fetch_start_date, datetime.min.time()),
            end_date=datetime.combine(request.end_date, datetime.min.time())
        )
        
        if df is None or df.empty:
            raise HTTPException(
                status_code=404, 
                detail=f"No data found for {request.ticker} in the specified date range"
            )
        
        # Calculate technical indicators if requested
        if request.indicators:
            indicator_names = [indicator.value for indicator in request.indicators]
            df = technical_service.calculate_indicators(df, indicator_names)
            
        # Crop the dataframe back strictly to the user-requested date window
        df = df[df.index >= pd.Timestamp(request.start_date)]
        
        if df.empty:
            raise HTTPException(
                status_code=404, 
                detail=f"No data found within strictly requested requested date range {request.ticker}"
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

        # Convert to response format
        data_points = []
        for index, row in df.iterrows():
            # Get technical indicators for this row
            tech_indicators = {}
            if request.indicators:
                for indicator in request.indicators:
                    indicator_name = indicator.value
                    
                    # Handle multi-component indicators
                    if indicator_name == 'macd':
                        for key in ['macd_line', 'macd_signal', 'macd_histogram']:
                            if key in df.columns:
                                v = safe_float(row.get(key))
                                if v is not None:
                                    tech_indicators[key] = v
                    elif indicator_name == 'bollinger_bands':
                        for key in ['bb_upper', 'bb_middle', 'bb_lower']:
                            if key in df.columns:
                                v = safe_float(row.get(key))
                                if v is not None:
                                    tech_indicators[key] = v
                    elif indicator_name == 'stochastic':
                        for key in ['stoch_k', 'stoch_d']:
                            if key in df.columns:
                                v = safe_float(row.get(key))
                                if v is not None:
                                    tech_indicators[key] = v
                    else:
                        # Single value indicators
                        if indicator_name in df.columns:
                            v = safe_float(row.get(indicator_name))
                            if v is not None:
                                tech_indicators[indicator_name] = v
            
            data_point = StockDataPoint(
                date=index.to_pydatetime(),
                open=float(row['Open']),
                high=float(row['High']),
                low=float(row['Low']),
                close=float(row['Close']),
                volume=int(row['Volume']),
                technical_indicators=tech_indicators
            )
            data_points.append(data_point)
        
        t_upper = request.ticker.upper()
        quote_currency = (
            "INR" if t_upper.endswith(".NS") or t_upper.endswith(".BO") else "USD"
        )
        # Prepare metadata
        metadata = {
            "total_points": len(data_points),
            "start_date": request.start_date.isoformat(),
            "end_date": request.end_date.isoformat(),
            "currency": quote_currency,
            "indicators_calculated": [indicator.value for indicator in request.indicators],
            "price_range": {
                "min": float(df['Close'].min()),
                "max": float(df['Close'].max()),
                "latest": float(df['Close'].iloc[-1])
            },
            "volume_stats": {
                "avg": float(df['Volume'].mean()),
                "max": int(df['Volume'].max()),
                "latest": int(df['Volume'].iloc[-1])
            },
            "data_source": "mock" if data_fetcher.is_using_mock_data() else "yahoo_finance",
            "mock_data_notice": "This is simulated data for demonstration purposes" if data_fetcher.is_using_mock_data() else None
        }
        
        response = StockDataResponse(
            ticker=request.ticker,
            data=data_points,
            metadata=metadata
        )
        
        logger.info(f"Successfully fetched {len(data_points)} data points for {request.ticker}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching stock data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch stock data: {str(e)}")

@router.get("/technical-analysis/{ticker}")
async def get_technical_analysis(
    ticker: str,
    start_date: date = Query(..., description="Start date for analysis"),
    end_date: date = Query(..., description="End date for analysis"),
    indicators: List[TechnicalIndicator] = Query(default=[], description="Technical indicators to calculate")
):
    """
    Get technical analysis for a stock with trend interpretation
    
    This endpoint provides technical analysis including calculated indicators
    and trend analysis based on multiple timeframes.
    """
    try:
        from datetime import timedelta
        import pandas as pd
        
        # Extend lookback period to allow 200-day rolling indicators to render fully
        fetch_start_date = start_date - timedelta(days=300)
        
        # Fetch stock data
        df = data_fetcher.fetch_stock_data(
            ticker=ticker,
            start_date=datetime.combine(fetch_start_date, datetime.min.time()),
            end_date=datetime.combine(end_date, datetime.min.time())
        )
        
        if df is None or df.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No data found for {ticker}"
            )
            
        # Calculate all requested indicators
        indicator_names = [indicator.value for indicator in indicators] if indicators else []
        
        # Add default indicators for trend analysis
        default_indicators = ['sma_20', 'sma_50', 'rsi', 'macd']
        all_indicators = list(set(indicator_names + default_indicators))
        
        df_with_indicators = technical_service.calculate_indicators(df, all_indicators)
        
        # Crop back to user's precise requested timeframe
        target_start = pd.Timestamp(start_date)
        df_requested = df[df.index >= target_start]
        df_with_indicators_requested = df_with_indicators[df_with_indicators.index >= target_start]
        
        if df_requested.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No data found for {ticker} within the strictly requested date range"
            )
        
        # Get latest indicator values using the latest date overall
        latest_values = technical_service.get_latest_indicator_values(df_with_indicators_requested, all_indicators)
        
        # Get trend analysis
        trend_analysis = technical_service.get_trend_analysis(df_with_indicators_requested)
        
        # Calculate price statistics using cropped frame
        price_stats = {
            "current_price": float(df_requested['Close'].iloc[-1]),
            "price_change_1d": float((df_requested['Close'].iloc[-1] - df_requested['Close'].iloc[-2]) / df_requested['Close'].iloc[-2] * 100) if len(df_requested) > 1 else 0.0,
            "price_change_5d": float((df_requested['Close'].iloc[-1] - df_requested['Close'].iloc[-6]) / df_requested['Close'].iloc[-6] * 100) if len(df_requested) > 5 else 0.0,
            "price_change_20d": float((df_requested['Close'].iloc[-1] - df_requested['Close'].iloc[-21]) / df_requested['Close'].iloc[-21] * 100) if len(df_requested) > 20 else 0.0,
            "volatility_20d": float(df_requested['Close'].pct_change().rolling(20).std().iloc[-1] * 100) if len(df_requested) > 20 else 0.0
        }
        
        return {
            "ticker": ticker,
            "analysis_date": datetime.now().isoformat(),
            "price_statistics": price_stats,
            "technical_indicators": latest_values,
            "trend_analysis": trend_analysis,
            "data_period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "total_days": len(df_requested)
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error performing technical analysis for {ticker}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to perform technical analysis: {str(e)}")

@router.get("/available-indicators")
async def get_available_indicators():
    """Get list of available technical indicators"""
    try:
        indicators_info = {
            "sma_20": {
                "name": "Simple Moving Average (20)",
                "description": "20-period simple moving average",
                "category": "Trend"
            },
            "sma_50": {
                "name": "Simple Moving Average (50)",
                "description": "50-period simple moving average",
                "category": "Trend"
            },
            "sma_200": {
                "name": "Simple Moving Average (200)",
                "description": "200-period simple moving average",
                "category": "Trend"
            },
            "ema_12": {
                "name": "Exponential Moving Average (12)",
                "description": "12-period exponential moving average",
                "category": "Trend"
            },
            "ema_26": {
                "name": "Exponential Moving Average (26)",
                "description": "26-period exponential moving average",
                "category": "Trend"
            },
            "rsi": {
                "name": "Relative Strength Index",
                "description": "14-period RSI momentum oscillator",
                "category": "Momentum"
            },
            "macd": {
                "name": "MACD",
                "description": "Moving Average Convergence Divergence",
                "category": "Momentum"
            },
            "bollinger_bands": {
                "name": "Bollinger Bands",
                "description": "20-period Bollinger Bands with 2 standard deviations",
                "category": "Volatility"
            },
            "vwap": {
                "name": "VWAP",
                "description": "Volume Weighted Average Price",
                "category": "Volume"
            },
            "stochastic": {
                "name": "Stochastic Oscillator",
                "description": "14-period stochastic oscillator",
                "category": "Momentum"
            }
        }
        
        return {
            "indicators": indicators_info,
            "categories": ["Trend", "Momentum", "Volatility", "Volume"],
            "total_count": len(indicators_info)
        }
        
    except Exception as e:
        logger.error(f"Error getting available indicators: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get available indicators")