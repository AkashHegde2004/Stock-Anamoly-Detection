import React, { useState, useEffect } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';

const Dashboard = () => {
  const [popularStocks, setPopularStocks] = useState([]);
  const [systemStatus, setSystemStatus] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      
      // Fetch popular stocks
      const stocksResponse = await axios.get('/api/stocks/popular');
      setPopularStocks(stocksResponse.data.stocks || []);
      
      // Fetch system status
      const statusResponse = await axios.get('/health');
      setSystemStatus(statusResponse.data);
      
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <div className="card">
        <div className="card-header">
          <h1 className="card-title">
            🚀 Intelligent Stock Market Analysis System
          </h1>
        </div>
        
        <div className="alert alert-info">
          <strong>Welcome!</strong> This system provides comprehensive stock market analysis including 
          anomaly detection, price prediction, and AI-powered investment insights for Indian stocks (NSE/BSE).
        </div>

        {systemStatus && (
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-value">✅</div>
              <div className="stat-label">System Status</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{popularStocks.length}</div>
              <div className="stat-label">Popular Stocks</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">5</div>
              <div className="stat-label">Analysis Tools</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">AI</div>
              <div className="stat-label">Powered Insights</div>
            </div>
          </div>
        )}
      </div>

      <div className="grid grid-2">
        <div className="card">
          <div className="card-header">
            <h2 className="card-title">🎯 Key Features</h2>
          </div>
          <div className="features-list">
            <div className="feature-item">
              <h3>📊 Real-time Data Fetching</h3>
              <p>Fetch live stock data from Yahoo Finance for Indian stocks (NSE/BSE)</p>
            </div>
            <div className="feature-item">
              <h3>🔍 Hybrid Anomaly Detection</h3>
              <p>LSTM Autoencoder + Isolation Forest + Statistical methods for robust anomaly detection</p>
            </div>
            <div className="feature-item">
              <h3>📈 Technical Analysis</h3>
              <p>User-selectable technical indicators including SMA, EMA, RSI, MACD, Bollinger Bands</p>
            </div>
            <div className="feature-item">
              <h3>🔮 Price Prediction</h3>
              <p>LSTM-based price prediction with user-selectable horizons (1, 7, 14, 30 days)</p>
            </div>
            <div className="feature-item">
              <h3>⚠️ Risk Analysis</h3>
              <p>Comprehensive risk metrics including volatility, drawdown, VaR, and Sharpe ratio</p>
            </div>
            <div className="feature-item">
              <h3>🤖 AI Insights</h3>
              <p>LLM-powered natural language explanations and investment recommendations</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="card-title">📋 Popular Indian Stocks</h2>
          </div>
          <div className="stocks-grid">
            {popularStocks.slice(0, 10).map((stock, index) => (
              <div key={index} className="stock-item">
                <span className="stock-symbol">{stock}</span>
              </div>
            ))}
          </div>
          {popularStocks.length > 10 && (
            <p className="text-muted mt-2">
              And {popularStocks.length - 10} more stocks available for analysis...
            </p>
          )}
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h2 className="card-title">🚀 Getting Started</h2>
        </div>
        <div className="getting-started">
          <div className="step">
            <h3>1. Stock Analysis</h3>
            <p>Start by selecting a stock and date range to fetch historical data and calculate technical indicators.</p>
          </div>
          <div className="step">
            <h3>2. Anomaly Detection</h3>
            <p>Use our hybrid anomaly detection system to identify unusual market patterns and events.</p>
          </div>
          <div className="step">
            <h3>3. Price Prediction</h3>
            <p>Generate future price predictions using our LSTM neural network with confidence bands.</p>
          </div>
          <div className="step">
            <h3>4. Risk Analysis</h3>
            <p>Evaluate investment risk using comprehensive metrics and get AI-powered insights.</p>
          </div>
        </div>
      </div>

      <style jsx>{`
        .features-list {
          display: grid;
          gap: 1rem;
        }
        
        .feature-item h3 {
          color: #667eea;
          margin-bottom: 0.5rem;
          font-size: 1rem;
        }
        
        .feature-item p {
          color: #666;
          font-size: 0.9rem;
          line-height: 1.4;
        }
        
        .stocks-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
          gap: 0.5rem;
        }
        
        .stock-item {
          background: #f8f9fa;
          padding: 0.5rem;
          border-radius: 5px;
          text-align: center;
          font-weight: 500;
          color: #667eea;
        }
        
        .getting-started {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
          gap: 1.5rem;
        }
        
        .step h3 {
          color: #667eea;
          margin-bottom: 0.5rem;
        }
        
        .step p {
          color: #666;
          line-height: 1.5;
        }
      `}</style>
    </div>
  );
};

export default Dashboard;