import React, { useState } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';
import { Line, Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { DEFAULT_STOCKS } from '../config/api';
import { formatPercentage, formatDate, formatErrorMessage, getRiskLevel, getDefaultDateRange } from '../utils/formatters';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
);

const RiskAnalysis = () => {
  const defaultDates = getDefaultDateRange();
  const [formData, setFormData] = useState({
    ticker: 'RELIANCE.NS',
    startDate: defaultDates.startDate,
    endDate: defaultDates.endDate
  });
  
  const [riskData, setRiskData] = useState(null);
  const [llmInsights, setLlmInsights] = useState(null);
  const [loading, setLoading] = useState(false);
  const [llmLoading, setLlmLoading] = useState(false);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const analyzeRisk = async () => {
    try {
      setLoading(true);
      
      const response = await axios.post('/api/risk/analyze', {
        ticker: formData.ticker,
        start_date: formData.startDate,
        end_date: formData.endDate
      });
      
      setRiskData(response.data);
      toast.success('Risk analysis completed!');
      
    } catch (error) {
      console.error('Error analyzing risk:', error);
      toast.error(formatErrorMessage(error));
    } finally {
      setLoading(false);
    }
  };

  const getLLMInsights = async () => {
    if (!riskData) {
      toast.error('Please run risk analysis first');
      return;
    }

    try {
      setLlmLoading(true);
      
      const response = await axios.post('/api/llm/risk-insights', {
        ticker: formData.ticker,
        risk_data: riskData
      });
      
      setLlmInsights(response.data);
      toast.success('AI insights generated!');
      
    } catch (error) {
      console.error('Error getting LLM insights:', error);
      toast.error(formatErrorMessage(error));
    } finally {
      setLlmLoading(false);
    }
  };

  const prepareVolatilityChart = () => {
    if (!riskData?.chart_data?.volatility) return null;

    const labels = riskData.chart_data.volatility.map(item => 
      formatDate(item.date, { month: 'short', day: 'numeric' })
    );
    
    return {
      labels,
      datasets: [
        {
          label: 'Rolling Volatility (20-day)',
          data: riskData.chart_data.volatility.map(item => item.volatility),
          borderColor: 'rgb(255, 99, 132)',
          backgroundColor: 'rgba(255, 99, 132, 0.1)',
          tension: 0.1
        }
      ]
    };
  };

  const prepareDrawdownChart = () => {
    if (!riskData?.chart_data?.drawdown) return null;

    const labels = riskData.chart_data.drawdown.map(item => 
      formatDate(item.date, { month: 'short', day: 'numeric' })
    );
    
    return {
      labels,
      datasets: [
        {
          label: 'Drawdown (%)',
          data: riskData.chart_data.drawdown.map(item => item.drawdown),
          backgroundColor: riskData.chart_data.drawdown.map(item => 
            item.drawdown < -10 ? 'rgba(255, 99, 132, 0.8)' : 'rgba(54, 162, 235, 0.8)'
          ),
          borderColor: 'rgba(54, 162, 235, 1)',
          borderWidth: 1
        }
      ]
    };
  };

  const getRiskLevelInfo = (sharpe) => {
    return getRiskLevel(sharpe, { low: 1.0, high: 0.5 });
  };

  return (
    <div className="risk-analysis">
      <div className="card">
        <div className="card-header">
          <h1 className="card-title">⚠️ Risk Analysis</h1>
        </div>
        
        <div className="form-row">
          <div className="form-group">
            <label className="form-label">Stock Ticker</label>
            <input
              type="text"
              name="ticker"
              value={formData.ticker}
              onChange={handleInputChange}
              className="form-control"
              placeholder="e.g., RELIANCE.NS"
              list="stock-suggestions"
            />
            <datalist id="stock-suggestions">
              {DEFAULT_STOCKS.map(stock => (
                <option key={stock} value={stock} />
              ))}
            </datalist>
          </div>
          
          <div className="form-group">
            <label className="form-label">Start Date</label>
            <input
              type="date"
              name="startDate"
              value={formData.startDate}
              onChange={handleInputChange}
              className="form-control"
            />
          </div>
          
          <div className="form-group">
            <label className="form-label">End Date</label>
            <input
              type="date"
              name="endDate"
              value={formData.endDate}
              onChange={handleInputChange}
              className="form-control"
            />
          </div>
        </div>

        <div className="button-group">
          <button 
            onClick={analyzeRisk} 
            disabled={loading}
            className="btn btn-primary"
          >
            {loading ? 'Analyzing Risk...' : 'Analyze Risk'}
          </button>
          
          {riskData && (
            <button 
              onClick={getLLMInsights} 
              disabled={llmLoading}
              className="btn btn-secondary"
            >
              {llmLoading ? 'Getting AI Insights...' : '🤖 Get AI Insights'}
            </button>
          )}
        </div>
      </div>

      {riskData && riskData.risk_metrics && (
        <>
          <div className="grid grid-4">
            <div className="card metric-card">
              <div className="metric-value">
                {formatPercentage(riskData.risk_metrics.volatility || 0)}
              </div>
              <div className="metric-label">Annualized Volatility</div>
            </div>
            
            <div className="card metric-card">
              <div className="metric-value">
                {formatPercentage(riskData.risk_metrics.max_drawdown || 0)}
              </div>
              <div className="metric-label">Maximum Drawdown</div>
            </div>
            
            <div className="card metric-card">
              <div className="metric-value">
                {(riskData.risk_metrics.sharpe_ratio || 0).toFixed(3)}
              </div>
              <div className="metric-label">Sharpe Ratio</div>
            </div>
            
            <div className="card metric-card">
              <div className={`metric-value text-${getRiskLevelInfo(riskData.risk_metrics.sharpe_ratio || 0).class}`}>
                {getRiskLevelInfo(riskData.risk_metrics.sharpe_ratio || 0).level}
              </div>
              <div className="metric-label">Risk Level</div>
            </div>
          </div>

          <div className="grid grid-2">
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">📊 Rolling Volatility</h3>
              </div>
              <div className="chart-container">
                <Line 
                  data={prepareVolatilityChart()} 
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                      legend: { position: 'top' },
                      title: {
                        display: true,
                        text: '20-Day Rolling Volatility (%)'
                      }
                    },
                    scales: {
                      y: { beginAtZero: true }
                    }
                  }}
                />
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <h3 className="card-title">📉 Drawdown Analysis</h3>
              </div>
              <div className="chart-container">
                <Bar 
                  data={prepareDrawdownChart()} 
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                      legend: { position: 'top' },
                      title: {
                        display: true,
                        text: 'Portfolio Drawdown (%)'
                      }
                    },
                    scales: {
                      y: { 
                        beginAtZero: false,
                        max: 0
                      }
                    }
                  }}
                />
              </div>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <h3 className="card-title">📋 Detailed Risk Metrics</h3>
            </div>
            <div className="risk-metrics-table">
              <div className="metric-row">
                <span className="metric-name">Value at Risk (95%)</span>
                <span className="metric-value">
                  {formatPercentage(riskData.risk_metrics.var_95 || 0)}
                </span>
              </div>
              <div className="metric-row">
                <span className="metric-name">Conditional VaR (95%)</span>
                <span className="metric-value">
                  {formatPercentage(riskData.risk_metrics.cvar_95 || 0)}
                </span>
              </div>
              <div className="metric-row">
                <span className="metric-name">Downside Deviation</span>
                <span className="metric-value">
                  {formatPercentage(riskData.risk_metrics.downside_deviation || 0)}
                </span>
              </div>
              <div className="metric-row">
                <span className="metric-name">Sortino Ratio</span>
                <span className="metric-value">
                  {(riskData.risk_metrics.sortino_ratio || 0).toFixed(3)}
                </span>
              </div>
              <div className="metric-row">
                <span className="metric-name">Beta (vs Market)</span>
                <span className="metric-value">
                  {riskData.risk_metrics.beta?.toFixed(3) || 'N/A'}
                </span>
              </div>
            </div>
          </div>
        </>
      )}

      {llmInsights && (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">🤖 AI Risk Assessment</h3>
          </div>
          <div className="llm-insights">
            <div className="insight-section">
              <h4>Risk Summary</h4>
              <p>{llmInsights.risk_analysis}</p>
            </div>
            
            <div className="insight-section">
              <h4>Investment Outlook</h4>
              <p>{llmInsights.future_outlook}</p>
            </div>
            
            <div className="insight-section">
              <h4>Recommendation</h4>
              <div className={`recommendation ${llmInsights.investment_action?.toLowerCase()}`}>
                <strong>{llmInsights.investment_action}</strong>
              </div>
              <p className="recommendation-reason">
                {llmInsights.anomaly_summary}
              </p>
            </div>
            
            <div className="insight-section">
              <h4>Confidence Level</h4>
              <div className="confidence-bar">
                <div 
                  className="confidence-fill" 
                  style={{ width: `${llmInsights.confidence_level || 75}%` }}
                ></div>
              </div>
              <span className="confidence-text">
                {llmInsights.confidence_level || 75}% Confidence
              </span>
            </div>
          </div>
        </div>
      )}

      <style jsx>{`
        .metric-card {
          text-align: center;
          padding: 1.5rem;
        }
        
        .metric-value {
          font-size: 2rem;
          font-weight: bold;
          color: #667eea;
          margin-bottom: 0.5rem;
        }
        
        .metric-label {
          color: #666;
          font-size: 0.9rem;
        }
        
        .text-success { color: #28a745; }
        .text-warning { color: #ffc107; }
        .text-danger { color: #dc3545; }
        
        .risk-metrics-table {
          display: grid;
          gap: 0.75rem;
        }
        
        .metric-row {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 0.75rem 0;
          border-bottom: 1px solid #eee;
        }
        
        .metric-row:last-child {
          border-bottom: none;
        }
        
        .metric-name {
          font-weight: 500;
        }
        
        .llm-insights {
          display: grid;
          gap: 1.5rem;
        }
        
        .insight-section h4 {
          color: #667eea;
          margin-bottom: 0.75rem;
        }
        
        .recommendation {
          display: inline-block;
          padding: 0.5rem 1rem;
          border-radius: 5px;
          font-weight: bold;
          margin-bottom: 0.5rem;
        }
        
        .recommendation.buy {
          background: #d4edda;
          color: #155724;
        }
        
        .recommendation.hold {
          background: #fff3cd;
          color: #856404;
        }
        
        .recommendation.sell {
          background: #f8d7da;
          color: #721c24;
        }
        
        .confidence-bar {
          width: 100%;
          height: 20px;
          background: #e9ecef;
          border-radius: 10px;
          overflow: hidden;
          margin-bottom: 0.5rem;
        }
        
        .confidence-fill {
          height: 100%;
          background: linear-gradient(90deg, #667eea, #764ba2);
          transition: width 0.3s ease;
        }
        
        .confidence-text {
          font-weight: 500;
          color: #667eea;
        }
        
        .button-group {
          display: flex;
          gap: 1rem;
          flex-wrap: wrap;
        }
      `}</style>
    </div>
  );
};

export default RiskAnalysis;