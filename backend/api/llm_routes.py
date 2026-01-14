"""
LLM Integration API Routes
Handles Gemini API integration for investment insights and explanations
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, List, Optional
import logging
from datetime import datetime

from services.llm_explainer import LLMExplainerService
from schemas.stock_schemas import (
    LLMInsightRequest, LLMInsightResponse, Anomaly, PredictionPoint, RiskMetrics
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize LLM service
llm_service = LLMExplainerService()

@router.post("/insights", response_model=LLMInsightResponse)
async def generate_investment_insights(request: LLMInsightRequest):
    """
    Generate comprehensive investment insights using Gemini LLM
    
    This endpoint combines anomaly detection results, price predictions,
    risk metrics, and technical indicators to provide natural language
    investment insights and recommendations.
    """
    try:
        logger.info(f"Generating LLM insights for {request.ticker}")
        
        # Generate insights using LLM service
        insights = await llm_service.generate_comprehensive_insights(
            ticker=request.ticker,
            anomalies=request.anomalies,
            predictions=request.predictions,
            risk_metrics=request.risk_metrics,
            technical_indicators=request.technical_indicators
        )
        
        response = LLMInsightResponse(
            anomaly_summary=insights['anomaly_summary'],
            technical_trend=insights['technical_trend'],
            risk_analysis=insights['risk_analysis'],
            future_outlook=insights['future_outlook'],
            investment_action=insights['investment_action'],
            confidence_level=insights['confidence_level'],
            timestamp=datetime.now()
        )
        
        logger.info(f"Successfully generated LLM insights for {request.ticker}")
        return response
        
    except Exception as e:
        logger.error(f"Error generating LLM insights: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate insights: {str(e)}")

@router.post("/explain-anomaly")
async def explain_specific_anomaly(
    ticker: str,
    anomaly: Anomaly,
    context_data: Dict = None
):
    """
    Get detailed LLM explanation for a specific anomaly
    
    Provides natural language explanation of why a particular
    anomaly was detected and its potential implications.
    """
    try:
        explanation = await llm_service.explain_anomaly(
            ticker=ticker,
            anomaly=anomaly,
            context_data=context_data or {}
        )
        
        return {
            "ticker": ticker,
            "anomaly_date": anomaly.date.isoformat(),
            "anomaly_type": anomaly.anomaly_type.value,
            "explanation": explanation,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error explaining anomaly: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to explain anomaly: {str(e)}")

@router.post("/market-summary")
async def generate_market_summary(
    ticker: str,
    recent_performance: Dict,
    market_context: Dict = None
):
    """
    Generate market summary and outlook for a stock
    
    Provides high-level market analysis and investment perspective
    based on recent performance and market conditions.
    """
    try:
        summary = await llm_service.generate_market_summary(
            ticker=ticker,
            recent_performance=recent_performance,
            market_context=market_context or {}
        )
        
        return {
            "ticker": ticker,
            "market_summary": summary,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error generating market summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate market summary: {str(e)}")

@router.post("/risk-explanation")
async def explain_risk_metrics(
    ticker: str,
    risk_metrics: RiskMetrics,
    comparison_data: Dict = None
):
    """
    Generate natural language explanation of risk metrics
    
    Translates complex risk metrics into beginner-friendly explanations
    with actionable insights for investment decisions.
    """
    try:
        explanation = await llm_service.explain_risk_metrics(
            ticker=ticker,
            risk_metrics=risk_metrics,
            comparison_data=comparison_data or {}
        )
        
        return {
            "ticker": ticker,
            "risk_explanation": explanation,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error explaining risk metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to explain risk metrics: {str(e)}")

@router.post("/prediction-analysis")
async def analyze_predictions(
    ticker: str,
    predictions: List[PredictionPoint],
    historical_accuracy: Dict = None
):
    """
    Analyze and explain price predictions
    
    Provides context and interpretation for price predictions,
    including confidence assessment and potential scenarios.
    """
    try:
        analysis = await llm_service.analyze_predictions(
            ticker=ticker,
            predictions=predictions,
            historical_accuracy=historical_accuracy or {}
        )
        
        return {
            "ticker": ticker,
            "prediction_analysis": analysis,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error analyzing predictions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze predictions: {str(e)}")

@router.get("/model-status")
async def get_llm_model_status():
    """Get status and configuration of the LLM service"""
    try:
        status = llm_service.get_service_status()
        return {
            "service_status": status,
            "model_info": {
                "provider": "Google Gemini",
                "model": "gemini-pro",
                "capabilities": [
                    "Natural language generation",
                    "Financial analysis",
                    "Risk interpretation",
                    "Investment insights"
                ]
            },
            "features": [
                "Anomaly explanation",
                "Technical analysis interpretation",
                "Risk metric translation",
                "Investment recommendations",
                "Market sentiment analysis"
            ]
        }
        
    except Exception as e:
        logger.error(f"Error getting LLM status: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get LLM status")

@router.post("/configure")
async def configure_llm_service(
    api_key: str,
    model_name: str = "gemini-pro",
    temperature: float = 0.3,
    max_tokens: int = 1000
):
    """
    Configure LLM service parameters
    
    Allows dynamic configuration of the LLM service including
    API key, model selection, and generation parameters.
    """
    try:
        success = llm_service.configure_service(
            api_key=api_key,
            model_name=model_name,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        if success:
            return {
                "message": "LLM service configured successfully",
                "configuration": {
                    "model": model_name,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to configure LLM service")
            
    except Exception as e:
        logger.error(f"Error configuring LLM service: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Configuration failed: {str(e)}")

@router.get("/usage-stats")
async def get_usage_statistics():
    """Get LLM service usage statistics"""
    try:
        stats = llm_service.get_usage_stats()
        return {
            "usage_statistics": stats,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting usage stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get usage statistics")