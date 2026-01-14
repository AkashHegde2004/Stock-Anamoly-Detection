import React, { useState } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { TECHNICAL_INDICATORS, DEFAULT_STOCKS } from '../config/api';
import { formatCurrency, formatLargeNumber, formatDate, formatErrorMessage, getDefaultDateRange } from '../utils/formatters';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const StockAnalysis = () => {
  const defaultDates = getDefaultDateRange();
  const [formData, setFormData] = useState({
    ticker: 'RELIANCE.NS',
    startDate: defaultDates.startDate,
    endDate: defaultDates.endDate,
    indicators: []
  });
  
  const [stockData, setStockData] = useState(null);
  const [loading, setLoading] = useState(false);

  const availableIndicators = TECHNICAL_INDICATORS;

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleIndicatorChange = (indicator) => {
    setFormData(prev => ({
      ...prev,
      indicators: prev.indicators.includes(indicator)
        ? prev.indicators.filter(i => i !== indicator)
        : [...prev.indicators, indicator]
    }));
  };

  const fetchStockData = async () => {
    try {
      setLoading(true);
      
      const response = await axios.post('/api/stocks/data', {
        ticker: formData.ticker,
        start_date: formData.startDate,
        end_date: formData.endDate,
        indicators: formData.indicators
      });
      
      setStockData(response.data);
      toast.success('Stock data fetched successfully!');
      
    } catch (error) {
      console.error('Error fetching stock data:', error);
      toast.error(formatErrorMessage(error));
    } finally {
      setLoading(false);
    }
  };

  const prepareChartData = () => {
    if (!stockData || !stockData.data) return null;

    const labels = stockData.data.map(item => 
      formatDate(item.date, { month: 'short', day: 'numeric' })
    );
    
    const datasets = [
      {
        label: 'Close Price',
        data: stockData.data.map(item => item.close),
        borderColor: 'rgb(102, 126, 234)',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        tension: 0.1
      }
    ];

    // Add technical indicators
    if (formData.indicators.includes('sma_20')) {
      datasets.push({
        label: 'SMA (20)',
        data: stockData.data.map(item => item.technical_indicators?.sma_20),
        borderColor: 'rgb(255, 99, 132)',
        backgroundColor: 'rgba(255, 99, 132, 0.1)',
        tension: 0.1
      });
    }

    if (formData.indicators.includes('sma_50')) {
      datasets.push({
        label: 'SMA (50)',
        data: stockData.data.map(item => item.technical_indicators?.sma_50),
        borderColor: 'rgb(54, 162, 235)',
        backgroundColor: 'rgba(54, 162, 235, 0.1)',
        tension: 0.1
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
        text: `${formData.ticker} Stock Price Analysis`
      },
    },
    scales: {
      y: {
        beginAtZero: false,
      },
    },
  };

  return (
    <div className="stock-analysis">
      <div className="card">
        <div className="card-header">
          <h1 className="card-title">📊 Stock Analysis</h1>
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

        <div className="form-group">
          <label className="form-label">Technical Indicators</label>
          <div className="indicators-grid">
            {availableIndicators.map(indicator => (
              <label key={indicator.value} className="indicator-checkbox">
                <input
                  type="checkbox"
                  checked={formData.indicators.includes(indicator.value)}
                  onChange={() => handleIndicatorChange(indicator.value)}
                />
                <span>{indicator.label}</span>
              </label>
            ))}
          </div>
        </div>

        <button 
          onClick={fetchStockData} 
          disabled={loading}
          className="btn btn-primary"
        >
          {loading ? 'Fetching Data...' : 'Analyze Stock'}
        </button>
      </div>

      {stockData && (
        <>
          <div className="card">
            <div className="card-header">
              <h2 className="card-title">📈 Price Chart</h2>
            </div>
            <div className="chart-container">
              <Line data={prepareChartData()} options={chartOptions} />
            </div>
          </div>

          <div className="grid grid-2">
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">📊 Stock Statistics</h3>
              </div>
              <div className="stats-list">
                <div className="stat-row">
                  <span>Current Price:</span>
                  <span className="text-info">
                    {formatCurrency(stockData.metadata?.price_range?.latest)}
                  </span>
                </div>
                <div className="stat-row">
                  <span>Price Range:</span>
                  <span>
                    {formatCurrency(stockData.metadata?.price_range?.min)} - 
                    {formatCurrency(stockData.metadata?.price_range?.max)}
                  </span>
                </div>
                <div className="stat-row">
                  <span>Average Volume:</span>
                  <span>{formatLargeNumber(stockData.metadata?.volume_stats?.avg)}</span>
                </div>
                <div className="stat-row">
                  <span>Data Points:</span>
                  <span>{stockData.metadata?.total_points}</span>
                </div>
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <h3 className="card-title">🎯 Analysis Summary</h3>
              </div>
              <div className="analysis-summary">
                <p>
                  <strong>Ticker:</strong> {stockData.ticker}
                </p>
                <p>
                  <strong>Period:</strong> {stockData.metadata?.start_date} to {stockData.metadata?.end_date}
                </p>
                <p>
                  <strong>Indicators:</strong> {stockData.metadata?.indicators_calculated?.join(', ') || 'None'}
                </p>
                <div className="alert alert-info mt-3">
                  <strong>Next Steps:</strong> Use the anomaly detection and prediction tools 
                  to get deeper insights into this stock's behavior.
                </div>
              </div>
            </div>
          </div>
        </>
      )}

      <style jsx>{`
        .indicators-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
          gap: 0.5rem;
          margin-top: 0.5rem;
        }
        
        .indicator-checkbox {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          cursor: pointer;
        }
        
        .stats-list {
          display: grid;
          gap: 0.75rem;
        }
        
        .stat-row {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 0.5rem 0;
          border-bottom: 1px solid #eee;
        }
        
        .stat-row:last-child {
          border-bottom: none;
        }
        
        .analysis-summary p {
          margin-bottom: 0.5rem;
        }
      `}</style>
    </div>
  );
};

export default StockAnalysis;