"""
Pydantic schemas for stock-related API requests and responses
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from enum import Enum

class TechnicalIndicator(str, Enum):
    """Available technical indicators"""
    SMA_20 = "sma_20"
    SMA_50 = "sma_50"
    SMA_200 = "sma_200"
    EMA_12 = "ema_12"
    EMA_26 = "ema_26"
    RSI = "rsi"
    MACD = "macd"
    BOLLINGER_BANDS = "bollinger_bands"
    VWAP = "vwap"
    STOCHASTIC = "stochastic"

class PredictionHorizon(int, Enum):
    """Available prediction horizons in days"""
    ONE_DAY = 1
    ONE_WEEK = 7
    TWO_WEEKS = 14
    ONE_MONTH = 30

class AnomalyType(str, Enum):
    """Types of market anomalies"""
    PRICE_SPIKE = "price_spike"
    PRICE_CRASH = "price_crash"
    HIGH_VOLATILITY = "high_volatility"
    VOLUME_SHOCK = "volume_shock"
    TREND_BREAKOUT = "trend_breakout"
    TREND_BREAKDOWN = "trend_breakdown"

class StockDataRequest(BaseModel):
    """Request schema for fetching stock data"""
    ticker: str = Field(..., description="Stock ticker symbol (e.g., RELIANCE.NS)")
    start_date: date = Field(..., description="Start date for data fetching")
    end_date: date = Field(..., description="End date for data fetching")
    indicators: List[TechnicalIndicator] = Field(default=[], description="Technical indicators to compute")
    
    @validator('ticker')
    def validate_ticker(cls, v):
        if not v or len(v) < 2:
            raise ValueError('Ticker must be at least 2 characters long')
        return v.upper()
    
    @validator('end_date')
    def validate_date_range(cls, v, values):
        if 'start_date' in values and v <= values['start_date']:
            raise ValueError('End date must be after start date')
        return v

class StockDataPoint(BaseModel):
    """Individual stock data point"""
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    technical_indicators: Optional[Dict[str, float]] = {}

class StockDataResponse(BaseModel):
    """Response schema for stock data"""
    ticker: str
    data: List[StockDataPoint]
    metadata: Dict[str, Any]
    
class AnomalyDetectionRequest(BaseModel):
    """Request schema for anomaly detection"""
    ticker: str
    start_date: date
    end_date: date
    sensitivity: float = Field(default=0.05, ge=0.01, le=0.1, description="Anomaly detection sensitivity")
    methods: List[str] = Field(default=["lstm_autoencoder", "isolation_forest", "statistical"], 
                              description="Detection methods to use")

class Anomaly(BaseModel):
    """Individual anomaly detection result"""
    date: datetime
    anomaly_type: AnomalyType
    severity_score: float = Field(..., ge=0.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    supporting_indicators: Dict[str, float]
    description: str

class AnomalyDetectionResponse(BaseModel):
    """Response schema for anomaly detection"""
    ticker: str
    total_anomalies: int
    anomalies: List[Anomaly]
    detection_summary: Dict[str, int]
    historical_data: Optional[List[Dict]] = Field(default=None, description="Historical price data for chart visualization")
    
class PredictionRequest(BaseModel):
    """Request schema for price prediction"""
    ticker: str
    start_date: date
    end_date: date
    horizon: PredictionHorizon
    include_confidence_bands: bool = Field(default=True)
    
class PredictionPoint(BaseModel):
    """Individual prediction point"""
    date: datetime
    predicted_price: float
    confidence_lower: Optional[float] = None
    confidence_upper: Optional[float] = None
    
class PredictionResponse(BaseModel):
    """Response schema for price predictions"""
    ticker: str
    horizon_days: int
    predictions: List[PredictionPoint]
    model_metrics: Dict[str, float]
    last_actual_price: float
    currency: str = Field(default="INR", description="ISO 4217 currency for displaying prices")

class RiskMetrics(BaseModel):
    """Risk analysis metrics"""
    volatility: float
    max_drawdown: float
    downside_risk: float
    sharpe_ratio: float
    var_95: float  # Value at Risk at 95% confidence
    
class LLMInsightRequest(BaseModel):
    """Request schema for LLM-generated insights"""
    ticker: str
    anomalies: List[Anomaly]
    predictions: List[PredictionPoint]
    risk_metrics: RiskMetrics
    technical_indicators: Dict[str, float]
    
class LLMInsightResponse(BaseModel):
    """Response schema for LLM insights"""
    anomaly_summary: str
    technical_trend: str
    risk_analysis: str
    future_outlook: str
    investment_action: str  # Buy/Hold/Sell (educational only)
    confidence_level: str
    timestamp: datetime