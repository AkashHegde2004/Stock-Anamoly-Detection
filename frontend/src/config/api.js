// API Configuration
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const API_ENDPOINTS = {
  // Stock data endpoints
  STOCK_DATA: '/api/stocks/data',
  POPULAR_STOCKS: '/api/stocks/popular',
  
  // Anomaly detection endpoints
  DETECT_ANOMALIES: '/api/anomalies/detect',
  
  // Prediction endpoints
  PREDICT_PRICES: '/api/predictions/predict',
  
  // Risk analysis endpoints
  ANALYZE_RISK: '/api/risk/analyze',
  
  // LLM endpoints
  LLM_INSIGHTS: '/api/llm/insights',
  LLM_RISK_INSIGHTS: '/api/llm/risk-insights',
  LLM_ANOMALY_INSIGHTS: '/api/llm/anomaly-insights',
  
  // Health check
  HEALTH: '/health'
};

export const DEFAULT_STOCKS = [
  'RELIANCE.NS',
  'TCS.NS',
  'HDFCBANK.NS',
  'INFY.NS',
  'HINDUNILVR.NS',
  'ICICIBANK.NS',
  'KOTAKBANK.NS',
  'BHARTIARTL.NS',
  'ITC.NS',
  'SBIN.NS',
  'LT.NS',
  'ASIANPAINT.NS',
  'MARUTI.NS',
  'AXISBANK.NS',
  'WIPRO.NS',
  'ULTRACEMCO.NS',
  'NESTLEIND.NS',
  'BAJFINANCE.NS',
  'HCLTECH.NS',
  'POWERGRID.NS'
];

export const TECHNICAL_INDICATORS = [
  { value: 'sma_20', label: 'SMA (20)', description: 'Simple Moving Average - 20 days' },
  { value: 'sma_50', label: 'SMA (50)', description: 'Simple Moving Average - 50 days' },
  { value: 'sma_200', label: 'SMA (200)', description: 'Simple Moving Average - 200 days' },
  { value: 'ema_12', label: 'EMA (12)', description: 'Exponential Moving Average - 12 days' },
  { value: 'ema_26', label: 'EMA (26)', description: 'Exponential Moving Average - 26 days' },
  { value: 'rsi', label: 'RSI', description: 'Relative Strength Index' },
  { value: 'macd', label: 'MACD', description: 'Moving Average Convergence Divergence' },
  { value: 'bollinger_bands', label: 'Bollinger Bands', description: 'Bollinger Bands (20, 2)' },
  { value: 'vwap', label: 'VWAP', description: 'Volume Weighted Average Price' },
  { value: 'stochastic', label: 'Stochastic', description: 'Stochastic Oscillator' }
];

export const PREDICTION_HORIZONS = [
  { value: 1, label: '1 Day', description: 'Next trading day prediction' },
  { value: 7, label: '1 Week', description: '7 days ahead prediction' },
  { value: 14, label: '2 Weeks', description: '14 days ahead prediction' },
  { value: 30, label: '1 Month', description: '30 days ahead prediction' }
];

export const ANOMALY_DETECTION_METHODS = [
  { 
    value: 'lstm_autoencoder', 
    label: 'LSTM Autoencoder', 
    description: 'Deep learning based time-series anomaly detection' 
  },
  { 
    value: 'isolation_forest', 
    label: 'Isolation Forest', 
    description: 'Machine learning based multivariate anomaly detection' 
  },
  { 
    value: 'statistical', 
    label: 'Statistical Methods', 
    description: 'Statistical analysis for volatility and volume anomalies' 
  }
];

export const SENSITIVITY_LEVELS = [
  { value: 0.01, label: 'Very High (1%)', description: 'Detect even minor anomalies' },
  { value: 0.03, label: 'High (3%)', description: 'Detect significant anomalies' },
  { value: 0.05, label: 'Medium (5%)', description: 'Balanced anomaly detection' },
  { value: 0.07, label: 'Low (7%)', description: 'Only major anomalies' },
  { value: 0.10, label: 'Very Low (10%)', description: 'Only extreme anomalies' }
];

export default API_BASE_URL;