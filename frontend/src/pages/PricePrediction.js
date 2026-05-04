import React, { useState } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';
import { Line } from 'react-chartjs-2';
import { PREDICTION_HORIZONS, DEFAULT_STOCKS } from '../config/api';
import { formatMoney, formatPercentage, formatDate, formatErrorMessage, getDefaultDateRange, getValueColor } from '../utils/formatters';

const PricePrediction = () => {
  const defaultDates = getDefaultDateRange();
  const [formData, setFormData] = useState({
    ticker: 'RELIANCE.NS',
    startDate: defaultDates.startDate,
    endDate: defaultDates.endDate,
    horizon: 7,
    includeConfidenceBands: true
  });
  
  const [predictions, setPredictions] = useState(null);
  const [loading, setLoading] = useState(false);

  const horizonOptions = PREDICTION_HORIZONS;

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : (name === 'horizon' ? parseInt(value) : value)
    }));
  };

  const generatePredictions = async () => {
    try {
      setLoading(true);
      
      const response = await axios.post('/api/predictions/predict', {
        ticker: formData.ticker,
        start_date: formData.startDate,
        end_date: formData.endDate,
        horizon: formData.horizon,
        include_confidence_bands: formData.includeConfidenceBands
      });
      
      setPredictions(response.data);
      toast.success(`Generated ${response.data.predictions.length} predictions!`);
      
    } catch (error) {
      console.error('Error generating predictions:', error);
      toast.error(formatErrorMessage(error));
    } finally {
      setLoading(false);
    }
  };

  const preparePredictionChart = () => {
    if (!predictions || !predictions.predictions) return null;

    const labels = predictions.predictions.map(pred => 
      formatDate(pred.date, { month: 'short', day: 'numeric' })
    );
    
    const datasets = [
      {
        label: 'Predicted Price',
        data: predictions.predictions.map(pred => pred.predicted_price),
        borderColor: 'rgb(102, 126, 234)',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        tension: 0.1,
        fill: false
      }
    ];

    // Add confidence bands if available
    if (formData.includeConfidenceBands && predictions.predictions[0]?.confidence_upper) {
      datasets.push({
        label: 'Upper Confidence',
        data: predictions.predictions.map(pred => pred.confidence_upper),
        borderColor: 'rgba(102, 126, 234, 0.3)',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        borderDash: [5, 5],
        fill: false
      });
      
      datasets.push({
        label: 'Lower Confidence',
        data: predictions.predictions.map(pred => pred.confidence_lower),
        borderColor: 'rgba(102, 126, 234, 0.3)',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        borderDash: [5, 5],
        fill: '-1'
      });
    }

    return { labels, datasets };
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: `${formData.ticker} Price Predictions (${formData.horizon} days)`
      },
    },
    scales: {
      y: {
        beginAtZero: false,
      },
    },
  };

  const calculatePriceChange = () => {
    if (!predictions || predictions.predictions.length === 0) return null;
    
    const firstPrice = predictions.last_actual_price;
    const lastPrice = predictions.predictions[predictions.predictions.length - 1].predicted_price;
    const change = ((lastPrice - firstPrice) / firstPrice) * 100;
    
    return {
      absolute: lastPrice - firstPrice,
      percentage: change,
      direction: change > 0 ? 'up' : change < 0 ? 'down' : 'neutral'
    };
  };

  const predCurrency =
    predictions?.currency ||
    (/\.(NS|BO)$/i.test(formData.ticker) ? 'INR' : 'USD');

  return (
    <div className="price-prediction">
      <div className="card">
        <div className="card-header">
          <h1 className="card-title">🔮 Price Prediction</h1>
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
          
          <div className="form-group">
            <label className="form-label">Prediction Horizon</label>
            <select
              name="horizon"
              value={formData.horizon}
              onChange={handleInputChange}
              className="form-control"
            >
              {horizonOptions.map(option => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-group">
          <label className="checkbox-label">
            <input
              type="checkbox"
              name="includeConfidenceBands"
              checked={formData.includeConfidenceBands}
              onChange={handleInputChange}
            />
            <span>Include Confidence Bands</span>
          </label>
        </div>

        <button 
          onClick={generatePredictions} 
          disabled={loading}
          className="btn btn-primary"
        >
          {loading ? 'Generating Predictions...' : 'Generate Predictions'}
        </button>
      </div>

      {predictions && (
        <>
          <div className="card">
            <div className="card-header">
              <h2 className="card-title">📈 Prediction Results</h2>
            </div>
            
            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-value">{formatMoney(predictions.last_actual_price, predCurrency)}</div>
                <div className="stat-label">Current Price</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">
                  {formatMoney(predictions.predictions[predictions.predictions.length - 1]?.predicted_price, predCurrency)}
                </div>
                <div className="stat-label">Predicted Price</div>
              </div>
              <div className="stat-card">
                <div className={`stat-value`} style={{ color: getValueColor(calculatePriceChange()?.percentage) }}>
                  {formatPercentage(calculatePriceChange()?.percentage / 100)}
                </div>
                <div className="stat-label">Expected Change</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{predictions.horizon_days}</div>
                <div className="stat-label">Days Ahead</div>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <h2 className="card-title">📊 Prediction Chart</h2>
            </div>
            <div className="chart-container">
              <Line data={preparePredictionChart()} options={chartOptions} />
            </div>
          </div>

          <div className="grid grid-2">
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">🎯 Model Performance</h3>
              </div>
              <div className="model-metrics">
                <div className="metric-row">
                  <span>Training Loss:</span>
                  <span>{predictions.model_metrics?.training_loss?.toFixed(6)}</span>
                </div>
                <div className="metric-row">
                  <span>Validation Loss:</span>
                  <span>{predictions.model_metrics?.validation_loss?.toFixed(6)}</span>
                </div>
                <div className="metric-row">
                  <span>Training MSE:</span>
                  <span>{predictions.model_metrics?.training_mse?.toFixed(6)}</span>
                </div>
                <div className="metric-row">
                  <span>Training MAE:</span>
                  <span>{predictions.model_metrics?.training_mae?.toFixed(6)}</span>
                </div>
                <div className="metric-row">
                  <span>Epochs Trained:</span>
                  <span>{predictions.model_metrics?.epochs_trained}</span>
                </div>
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <h3 className="card-title">📋 Prediction Details</h3>
              </div>
              <div className="predictions-table">
                {predictions.predictions.slice(0, 5).map((pred, index) => (
                  <div key={index} className="prediction-row">
                    <div className="prediction-date">
                      {formatDate(pred.date)}
                    </div>
                    <div className="prediction-price">
                      {formatMoney(pred.predicted_price, predCurrency)}
                    </div>
                    {pred.confidence_lower && pred.confidence_upper && (
                      <div className="prediction-range">
                        {formatMoney(pred.confidence_lower, predCurrency)} - {formatMoney(pred.confidence_upper, predCurrency)}
                      </div>
                    )}
                  </div>
                ))}
                {predictions.predictions.length > 5 && (
                  <div className="text-muted text-center mt-2">
                    And {predictions.predictions.length - 5} more predictions...
                  </div>
                )}
              </div>
            </div>
          </div>

          <div className="card">
            <div className="alert alert-warning">
              <strong>Disclaimer:</strong> These predictions are generated using machine learning models 
              and are for educational purposes only. They should not be used as the sole basis for 
              investment decisions. Past performance does not guarantee future results.
            </div>
          </div>
        </>
      )}

      <style>{`
        .checkbox-label {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          cursor: pointer;
        }
        
        .model-metrics {
          display: grid;
          gap: 0.5rem;
        }
        
        .metric-row {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 0.5rem 0;
          border-bottom: 1px solid #eee;
        }
        
        .metric-row:last-child {
          border-bottom: none;
        }
        
        .predictions-table {
          display: grid;
          gap: 0.5rem;
        }
        
        .prediction-row {
          display: grid;
          grid-template-columns: 1fr 1fr 1fr;
          gap: 1rem;
          padding: 0.75rem;
          background: #f8f9fa;
          border-radius: 5px;
          align-items: center;
        }
        
        .prediction-date {
          font-weight: 500;
          color: #333;
        }
        
        .prediction-price {
          font-weight: bold;
          color: #667eea;
          text-align: center;
        }
        
        .prediction-range {
          font-size: 0.9rem;
          color: #666;
          text-align: right;
        }
        
        @media (max-width: 768px) {
          .prediction-row {
            grid-template-columns: 1fr;
            text-align: center;
          }
          
          .prediction-range {
            text-align: center;
          }
        }
      `}</style>
    </div>
  );
};

export default PricePrediction;