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
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { TECHNICAL_INDICATORS, DEFAULT_STOCKS } from '../config/api';
import { formatMoney, formatLargeNumber, formatDate, formatErrorMessage, getDefaultDateRange } from '../utils/formatters';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler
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

  const quoteCurrency =
    stockData?.metadata?.currency ||
    (/\.(NS|BO)$/i.test(formData.ticker) ? 'INR' : 'USD');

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

  const prepareMainChartData = () => {
    if (!stockData || !stockData.data) return null;

    const labels = stockData.data.map(item => 
      formatDate(item.date, { month: 'short', day: 'numeric' })
    );
    
    // Calculate if trend is positive or negative
    const startPrice = stockData.data[0].close;
    const endPrice = stockData.data[stockData.data.length - 1].close;
    const isPositive = endPrice >= startPrice;
    
    // Trading app aesthetics for the main line
    const mainColor = isPositive ? 'rgb(14, 203, 129)' : 'rgb(246, 70, 93)';
    const mainBg = isPositive ? 'rgba(14, 203, 129, 0.1)' : 'rgba(246, 70, 93, 0.1)';

    const datasets = [
      {
        label: 'Close Price',
        data: stockData.data.map(item => item.close),
        borderColor: mainColor,
        backgroundColor: mainBg,
        borderWidth: 2,
        tension: 0.1,
        pointRadius: 0,
        pointHoverRadius: 5,
        fill: true,
        yAxisID: 'y'
      }
    ];

    const indicatorConfig = {
      sma_20: { label: 'SMA (20)', color: 'rgb(255, 99, 132)' },
      sma_50: { label: 'SMA (50)', color: 'rgb(54, 162, 235)' },
      sma_200: { label: 'SMA (200)', color: 'rgb(153, 102, 255)' },
      ema_12: { label: 'EMA (12)', color: 'rgb(255, 159, 64)' },
      ema_26: { label: 'EMA (26)', color: 'rgb(201, 203, 207)' },
      vwap: { label: 'VWAP', color: 'rgb(75, 192, 192)' }
    };

    formData.indicators.forEach(ind => {
      // Standard Price-bound overlays
      if (indicatorConfig[ind]) {
        datasets.push({
          label: indicatorConfig[ind].label,
          data: stockData.data.map(item => item.technical_indicators?.[ind]),
          borderColor: indicatorConfig[ind].color,
          backgroundColor: indicatorConfig[ind].color.replace(')', ', 0.1)').replace('rgb', 'rgba'),
          tension: 0.1,
          borderWidth: 1.5,
          pointRadius: 0,
          yAxisID: 'y'
        });
      }
      
      // Multi-component overlays
      if (ind === 'bollinger_bands') {
        datasets.push(
          { label: 'BB Upper', data: stockData.data.map(item => item.technical_indicators?.bb_upper), borderColor: 'rgba(100, 100, 100, 0.5)', borderDash: [5, 5], borderWidth: 1, pointRadius: 0, yAxisID: 'y', fill: false },
          { label: 'BB Lower', data: stockData.data.map(item => item.technical_indicators?.bb_lower), borderColor: 'rgba(100, 100, 100, 0.5)', borderDash: [5, 5], borderWidth: 1, pointRadius: 0, yAxisID: 'y', fill: false }
        );
      }
    });

    return { labels, datasets };
  };

  const mainChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      mode: 'index',
      intersect: false,
    },
    plugins: {
      legend: { position: 'top', labels: { usePointStyle: true, boxWidth: 6 } },
      title: { display: true, text: `${formData.ticker} Price Chart` },
    },
    scales: {
      y: {
        type: 'linear',
        display: true,
        position: 'left',
        title: { display: true, text: 'Price' }
      }
    },
  };

  const getSubchartData = (type) => {
    if (!stockData || !stockData.data) return null;
    const labels = stockData.data.map(item => formatDate(item.date, { month: 'short', day: 'numeric' }));
    
    if (type === 'rsi') {
      return {
        labels,
        datasets: [{ label: 'RSI', data: stockData.data.map(item => item.technical_indicators?.rsi), borderColor: 'rgb(255, 99, 132)', borderWidth: 1.5, pointRadius: 0 }]
      };
    }
    if (type === 'stochastic') {
      return {
        labels,
        datasets: [
          { label: 'Stoch %K', data: stockData.data.map(item => item.technical_indicators?.stoch_k), borderColor: 'rgb(54, 162, 235)', borderWidth: 1.5, pointRadius: 0 },
          { label: 'Stoch %D', data: stockData.data.map(item => item.technical_indicators?.stoch_d), borderColor: 'rgb(255, 159, 64)', borderWidth: 1.5, borderDash: [2, 2], pointRadius: 0 }
        ]
      };
    }
    if (type === 'macd') {
      return {
        labels,
        datasets: [
          { label: 'MACD Line', data: stockData.data.map(item => item.technical_indicators?.macd_line), borderColor: 'rgb(75, 192, 192)', borderWidth: 1.5, pointRadius: 0 },
          { label: 'MACD Signal', data: stockData.data.map(item => item.technical_indicators?.macd_signal), borderColor: 'rgb(255, 99, 132)', borderWidth: 1.5, borderDash: [5, 5], pointRadius: 0 },
          { label: 'MACD Hist', type: 'bar', data: stockData.data.map(item => item.technical_indicators?.macd_histogram), backgroundColor: 'rgba(153, 102, 255, 0.5)' }
        ]
      };
    }
    return null;
  };

  const getSubchartOptions = (type, title) => ({
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: 'index', intersect: false },
    plugins: { legend: { position: 'top', labels: { usePointStyle: true, boxWidth: 6 } }, title: { display: true, text: title } },
    scales: {
      y: { type: 'linear', display: true, position: 'right', ...(type !== 'macd' ? { min: 0, max: 100 } : {}), title: { display: true, text: title } }
    }
  });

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
              <Line data={prepareMainChartData()} options={mainChartOptions} />
            </div>
          </div>
          
          {formData.indicators.includes('rsi') && (
            <div className="card" style={{ marginTop: '20px' }}>
              <div className="chart-container" style={{ height: '300px' }}>
                <Line data={getSubchartData('rsi')} options={getSubchartOptions('rsi', 'Relative Strength Index (RSI)')} />
              </div>
            </div>
          )}

          {formData.indicators.includes('macd') && (
            <div className="card" style={{ marginTop: '20px' }}>
              <div className="chart-container" style={{ height: '300px' }}>
                <Line data={getSubchartData('macd')} options={getSubchartOptions('macd', 'MACD')} />
              </div>
            </div>
          )}

          {formData.indicators.includes('stochastic') && (
            <div className="card" style={{ marginTop: '20px' }}>
              <div className="chart-container" style={{ height: '300px' }}>
                <Line data={getSubchartData('stochastic')} options={getSubchartOptions('stochastic', 'Stochastic Oscillator')} />
              </div>
            </div>
          )}

          <div className="grid grid-2">
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">📊 Stock Statistics</h3>
              </div>
              <div className="stats-list">
                <div className="stat-row">
                  <span>Current Price:</span>
                  <span className="text-info">
                    {formatMoney(stockData.metadata?.price_range?.latest, quoteCurrency)}
                  </span>
                </div>
                <div className="stat-row">
                  <span>Price Range:</span>
                  <span>
                    {formatMoney(stockData.metadata?.price_range?.min, quoteCurrency)} - 
                    {formatMoney(stockData.metadata?.price_range?.max, quoteCurrency)}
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

      <style>{`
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