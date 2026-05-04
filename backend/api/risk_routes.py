"""
Risk Analysis API Routes
Handles comprehensive risk analysis including volatility, drawdown, and LLM insights
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import pandas as pd
import numpy as np
from datetime import datetime, date
import logging

from services.data_fetcher import StockDataFetcher
from services.risk_analysis import RiskAnalysisService
from services.llm_explainer import LLMExplainerService

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
data_fetcher = StockDataFetcher()
risk_service = RiskAnalysisService()
llm_service = LLMExplainerService()

@router.post("/analyze")
async def analyze_risk(request: Dict[str, Any]):
    """
    Comprehensive risk analysis for a stock
    
    Analyzes volatility, drawdown, VaR, and other risk metrics
    """
    try:
        ticker = request.get("ticker")
        start_date = datetime.fromisoformat(request.get("start_date")).date()
        end_date = datetime.fromisoformat(request.get("end_date")).date()
        
        logger.info(f"Starting risk analysis for {ticker} from {start_date} to {end_date}")
        
        # Fetch stock data
        df = data_fetcher.fetch_stock_data(
            ticker=ticker,
            start_date=datetime.combine(start_date, datetime.min.time()),
            end_date=datetime.combine(end_date, datetime.min.time())
        )
        
        if df is None or df.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No data found for {ticker} in the specified date range"
            )
        
        if len(df) < 30:
            raise HTTPException(
                status_code=400,
                detail="Insufficient data for risk analysis (minimum 30 data points required)"
            )
        
        # Calculate risk metrics
        risk_metrics = risk_service.calculate_comprehensive_risk_metrics(df)
        
        # Get risk interpretation
        risk_interpretation = risk_service.get_risk_interpretation(risk_metrics)
        
        # Helper to safely convert float values — returns None for NaN/Infinity
        def safe_float(val):
            try:
                f = float(val)
                if pd.isna(f) or not np.isfinite(f):
                    return None
                return f
            except (TypeError, ValueError):
                return None

        # Sanitize risk metrics
        sanitized_metrics = {}
        for k, v in risk_metrics.items():
            if isinstance(v, (float, int, np.floating, np.integer)):
                sanitized_metrics[k] = safe_float(v)
            else:
                sanitized_metrics[k] = v

        # Prepare historical data for charts
        historical_data = []
        for index, row in df.iterrows():
            historical_data.append({
                "date": index.strftime("%Y-%m-%d"),
                "close": safe_float(row.get('Close', 0)),
                "volume": int(row.get('Volume', 0)),
                "returns": safe_float(row.get('returns', 0))
            })
        
        # Calculate rolling metrics for charts
        df['returns'] = df['Close'].pct_change()
        df['rolling_volatility'] = df['returns'].rolling(window=20).std() * np.sqrt(252) * 100
        df['cumulative_returns'] = (1 + df['returns']).cumprod() - 1
        df['running_max'] = df['cumulative_returns'].expanding().max()
        df['drawdown'] = (df['cumulative_returns'] - df['running_max']) * 100
        
        # Prepare chart data
        volatility_chart_data = []
        drawdown_chart_data = []
        
        for index, row in df.iterrows():
            v = safe_float(row.get('rolling_volatility'))
            if v is not None:
                volatility_chart_data.append({
                    "date": index.strftime("%Y-%m-%d"),
                    "volatility": v
                })
            
            d = safe_float(row.get('drawdown'))
            if d is not None:
                drawdown_chart_data.append({
                    "date": index.strftime("%Y-%m-%d"),
                    "drawdown": d
                })
        
        response = {
            "ticker": ticker,
            "analysis_date": datetime.now().isoformat(),
            "period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "total_days": len(df)
            },
            "risk_metrics": sanitized_metrics,
            "risk_interpretation": risk_interpretation,
            "historical_data": historical_data,
            "chart_data": {
                "volatility": volatility_chart_data,
                "drawdown": drawdown_chart_data
            }
        }
        
        logger.info(f"Successfully completed risk analysis for {ticker}")
        
        # Final debug check for NaNs in the response dictionary
        def check_nans(d, path=""):
            if isinstance(d, dict):
                for k, v in d.items():
                    check_nans(v, f"{path}.{k}")
            elif isinstance(d, list):
                for i, v in enumerate(d[:10]): # Check first 10 items
                    check_nans(v, f"{path}[{i}]")
            elif isinstance(d, float):
                if pd.isna(d) or not np.isfinite(d):
                    logger.error(f"FOUND NON-JSON COMPLIANT FLOAT: {path} = {d}")
        
        check_nans(response)
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in risk analysis: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error during risk analysis: {str(e)}"
        )

@router.get("/groq-status")
async def groq_status():
    """
    Check whether Groq is configured (no API key values are returned).
    Use when Risk AI insights show 'Groq not enabled' to see missing key vs client error.
    """
    return llm_service.get_groq_diagnostics()


@router.post("/llm-insights")
async def get_llm_risk_insights(request: Dict[str, Any]):
    """
    Get LLM-powered insights for risk analysis
    """
    try:
        ticker = request.get("ticker")
        risk_data = request.get("risk_data")
        
        if not risk_data:
            raise HTTPException(
                status_code=400,
                detail="Risk data is required for LLM insights"
            )
        
        logger.info(f"Generating LLM insights for {ticker}")
        
        # Generate detailed structured report using Groq
        insights = llm_service.generate_groq_risk_report(
            ticker=ticker,
            risk_metrics=risk_data.get("risk_metrics", {}),
            risk_interpretation=risk_data.get("risk_interpretation", {})
        )
        
        response = {
            "ticker": ticker,
            "insights": insights,
            "generated_at": datetime.now().isoformat()
        }
        
        logger.info(f"Successfully generated LLM insights for {ticker}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating LLM insights: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate LLM insights: {str(e)}"
        )

@router.get("/metrics-info")
async def get_risk_metrics_info():
    """
    Get information about available risk metrics
    """
    try:
        metrics_info = {
            "volatility": {
                "name": "Volatility",
                "description": "Annualized standard deviation of returns",
                "interpretation": {
                    "low": "< 15%",
                    "medium": "15% - 30%",
                    "high": "> 30%"
                }
            },
            "max_drawdown": {
                "name": "Maximum Drawdown",
                "description": "Largest peak-to-trough decline",
                "interpretation": {
                    "low": "< 10%",
                    "medium": "10% - 25%",
                    "high": "> 25%"
                }
            },
            "sharpe_ratio": {
                "name": "Sharpe Ratio",
                "description": "Risk-adjusted return measure",
                "interpretation": {
                    "poor": "< 0.5",
                    "acceptable": "0.5 - 1.0",
                    "good": "1.0 - 2.0",
                    "excellent": "> 2.0"
                }
            },
            "var_95": {
                "name": "Value at Risk (95%)",
                "description": "Maximum expected loss at 95% confidence",
                "interpretation": {
                    "low": "< 2%",
                    "medium": "2% - 5%",
                    "high": "> 5%"
                }
            },
            "beta": {
                "name": "Beta",
                "description": "Sensitivity to market movements",
                "interpretation": {
                    "defensive": "< 0.8",
                    "neutral": "0.8 - 1.2",
                    "aggressive": "> 1.2"
                }
            }
        }
        
        return {
            "metrics": metrics_info,
            "categories": ["Volatility", "Drawdown", "Risk-Adjusted Returns", "Market Risk"],
            "total_count": len(metrics_info)
        }
        
    except Exception as e:
        logger.error(f"Error getting risk metrics info: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get risk metrics information")