import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';
import Chart from 'chart.js/auto';
import { ANOMALY_DETECTION_METHODS, SENSITIVITY_LEVELS, DEFAULT_STOCKS } from '../config/api';
import { formatDate, formatErrorMessage, getAnomalyTypeInfo, getDefaultDateRange } from '../utils/formatters';

const AnomalyDetection = () => {
  const defaultDates = getDefaultDateRange();
  const [formData, setFormData] = useState({
    ticker: 'RELIANCE.NS',
    startDate: defaultDates.startDate,
    endDate: defaultDates.endDate,
    sensitivity: 0.05,
    methods: ['lstm_autoencoder', 'isolation_forest', 'statistical']
  });
  
  const [anomalies, setAnomalies] = useState(null);
  const [loading, setLoading] = useState(false);
  const chartRef = useRef(null);
  const chartInstance = useRef(null);

  const detectionMethods = ANOMALY_DETECTION_METHODS;

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: name === 'sensitivity' ? parseFloat(value) : value
    }));
  };

  const handleMethodChange = (method) => {
    setFormData(prev => ({
      ...prev,
      methods: prev.methods.includes(method)
        ? prev.methods.filter(m => m !== method)
        : [...prev.methods, method]
    }));
  };

  const detectAnomalies = async () => {
    try {
      setLoading(true);
      
      const response = await axios.post('/api/anomalies/detect', {
        ticker: formData.ticker,
        start_date: formData.startDate,
        end_date: formData.endDate,
        sensitivity: formData.sensitivity,
        methods: formData.methods
      });
      
      setAnomalies(response.data);
      toast.success(`Detected ${response.data.total_anomalies} anomalies!`);
      
    } catch (error) {
      console.error('Error detecting anomalies:', error);
      toast.error(formatErrorMessage(error));
    } finally {
      setLoading(false);
    }
  };

  const getAnomalyTypeColor = (type) => {
    return getAnomalyTypeInfo(type).color;
  };

  const getAnomalyTypeIcon = (type) => {
    return getAnomalyTypeInfo(type).icon;
  };

  // Create chart with anomaly markers
  const createAnomalyChart = (data) => {
    if (chartInstance.current) {
      chartInstance.current.destroy();
    }

    const ctx = chartRef.current.getContext('2d');
    
    // Prepare price data
    const priceData = data.historical_data.map((item, index) => ({
      x: item.date,
      y: item.close
    }));

    console.log('Chart data - Price points:', priceData.length);
    console.log('Chart data - Anomalies:', data.anomalies.length);
    console.log('Sample price data:', priceData.slice(0, 3));
    console.log('Sample anomaly data:', data.anomalies.slice(0, 3));

    // Group anomalies by type for different datasets
    const anomalyTypes = {};
    data.anomalies.forEach(anomaly => {
      if (!anomalyTypes[anomaly.anomaly_type]) {
        anomalyTypes[anomaly.anomaly_type] = [];
      }
      
      // Find the corresponding price data point
      // Convert anomaly date to match historical data format
      const anomalyDate = anomaly.date.split('T')[0]; // Remove time part if present
      const pricePoint = data.historical_data.find(item => item.date === anomalyDate);
      
      if (pricePoint) {
        anomalyTypes[anomaly.anomaly_type].push({
          x: anomalyDate,
          y: pricePoint.close,
          severity: anomaly.severity_score,
          confidence: anomaly.confidence,
          description: anomaly.description
        });
      } else {
        console.warn(`No price data found for anomaly date: ${anomalyDate}`);
      }
    });

    console.log('Grouped anomaly types:', Object.keys(anomalyTypes));
    console.log('Anomaly points per type:', Object.entries(anomalyTypes).map(([type, points]) => [type, points.length]));

    // Create datasets
    const datasets = [
      {
        label: 'Stock Price',
        data: priceData,
        borderColor: '#667eea',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        borderWidth: 2,
        fill: false,
        type: 'line',
        pointRadius: 0,
        pointHoverRadius: 4,
        order: 1
      }
    ];

    // Add anomaly datasets
    Object.entries(anomalyTypes).forEach(([type, points]) => {
      const typeInfo = getAnomalyTypeInfo(type);
      datasets.push({
        label: type.replace('_', ' ').toUpperCase(),
        data: points,
        backgroundColor: typeInfo.color,
        borderColor: typeInfo.color,
        borderWidth: 2,
        pointRadius: points.map(p => Math.max(6, 4 + (p.severity * 8))), // Ensure minimum size
        pointHoverRadius: points.map(p => Math.max(8, 6 + (p.severity * 10))),
        type: 'scatter',
        showLine: false,
        order: 0 // Show anomalies on top
      });
    });

    console.log('Total datasets:', datasets.length);

    chartInstance.current = new Chart(ctx, {
      type: 'line',
      data: { datasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: {
          intersect: false,
          mode: 'index'
        },
        plugins: {
          title: {
            display: true,
            text: `${data.ticker} - Anomaly Detection Results`,
            font: { size: 16, weight: 'bold' }
          },
          legend: {
            display: true,
            position: 'top'
          },
          tooltip: {
            callbacks: {
              title: function(context) {
                return formatDate(context[0].parsed.x);
              },
              label: function(context) {
                const dataset = context.dataset;
                if (dataset.label === 'Stock Price') {
                  return `Price: ₹${context.parsed.y.toFixed(2)}`;
                } else {
                  const point = dataset.data[context.dataIndex];
                  return [
                    `${dataset.label}`,
                    `Price: ₹${context.parsed.y.toFixed(2)}`,
                    `Severity: ${(point.severity * 100).toFixed(1)}%`,
                    `Confidence: ${(point.confidence * 100).toFixed(1)}%`,
                    `${point.description}`
                  ];
                }
              }
            }
          }
        },
        scales: {
          x: {
            type: 'time',
            time: {
              parser: 'yyyy-MM-dd',
              displayFormats: {
                day: 'MMM dd',
                week: 'MMM dd',
                month: 'MMM yyyy'
              }
            },
            title: {
              display: true,
              text: 'Date'
            }
          },
          y: {
            title: {
              display: true,
              text: 'Price (₹)'
            },
            beginAtZero: false
          }
        }
      }
    });
  };

  // Effect to create chart when anomalies data changes
  useEffect(() => {
    if (anomalies && anomalies.historical_data && chartRef.current) {
      createAnomalyChart(anomalies);
    }
    
    return () => {
      if (chartInstance.current) {
        chartInstance.current.destroy();
      }
    };
  }, [anomalies]);

  return (
    <div className="anomaly-detection">
      <div className="card">
        <div className="card-header">
          <h1 className="card-title">🔍 Anomaly Detection</h1>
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
            <label className="form-label">Sensitivity</label>
            <select
              name="sensitivity"
              value={formData.sensitivity}
              onChange={handleInputChange}
              className="form-control"
            >
              {SENSITIVITY_LEVELS.map(level => (
                <option key={level.value} value={level.value}>
                  {level.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-group">
          <label className="form-label">Detection Methods</label>
          <div className="methods-grid">
            {detectionMethods.map(method => (
              <label key={method.value} className="method-checkbox">
                <input
                  type="checkbox"
                  checked={formData.methods.includes(method.value)}
                  onChange={() => handleMethodChange(method.value)}
                />
                <span>{method.label}</span>
              </label>
            ))}
          </div>
        </div>

        <button 
          onClick={detectAnomalies} 
          disabled={loading || formData.methods.length === 0}
          className="btn btn-primary"
        >
          {loading ? 'Detecting Anomalies...' : 'Detect Anomalies'}
        </button>
      </div>

      {anomalies && (
        <>
          <div className="card">
            <div className="card-header">
              <h2 className="card-title">📊 Detection Summary</h2>
            </div>
            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-value">{anomalies.total_anomalies}</div>
                <div className="stat-label">Total Anomalies</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{anomalies.detection_summary?.price_spikes || 0}</div>
                <div className="stat-label">Price Spikes</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{anomalies.detection_summary?.price_crashes || 0}</div>
                <div className="stat-label">Price Crashes</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{anomalies.detection_summary?.high_volatility || 0}</div>
                <div className="stat-label">High Volatility</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{anomalies.detection_summary?.volume_shocks || 0}</div>
                <div className="stat-label">Volume Shocks</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{anomalies.detection_summary?.trend_breakouts || 0}</div>
                <div className="stat-label">Trend Breakouts</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{anomalies.detection_summary?.trend_breakdowns || 0}</div>
                <div className="stat-label">Trend Breakdowns</div>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <h2 className="card-title">📈 Price Chart with Anomalies</h2>
            </div>
            <div className="chart-container">
              <canvas ref={chartRef}></canvas>
            </div>
            <div className="chart-legend">
              <h4>Anomaly Types:</h4>
              <div className="legend-items">
                {Object.keys(anomalies.detection_summary || {}).map(type => {
                  if (type === 'total_anomalies') return null;
                  const typeInfo = getAnomalyTypeInfo(type);
                  return (
                    <div key={type} className="legend-item">
                      <div 
                        className="legend-color" 
                        style={{ backgroundColor: typeInfo.color }}
                      ></div>
                      <span>{typeInfo.icon} {type.replace('_', ' ').toUpperCase()}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <h2 className="card-title">🎯 Detected Anomalies</h2>
            </div>
            
            {anomalies.anomalies.length === 0 ? (
              <div className="alert alert-info">
                No anomalies detected with the current settings. Try adjusting the sensitivity or date range.
              </div>
            ) : (
              <div className="anomalies-list">
                {anomalies.anomalies.map((anomaly, index) => (
                  <div key={index} className="anomaly-card">
                    <div className="anomaly-header">
                      <div className="anomaly-type">
                        <span className="anomaly-icon">
                          {getAnomalyTypeIcon(anomaly.anomaly_type)}
                        </span>
                        <span 
                          className="anomaly-type-label"
                          style={{ color: getAnomalyTypeColor(anomaly.anomaly_type) }}
                        >
                          {anomaly.anomaly_type.replace('_', ' ').toUpperCase()}
                        </span>
                      </div>
                      <div className="anomaly-date">
                        {formatDate(anomaly.date)}
                      </div>
                    </div>
                    
                    <div className="anomaly-details">
                      <p className="anomaly-description">{anomaly.description}</p>
                      
                      <div className="anomaly-metrics">
                        <div className="metric">
                          <span>Severity:</span>
                          <div className="severity-bar">
                            <div 
                              className="severity-fill"
                              style={{ 
                                width: `${anomaly.severity_score * 100}%`,
                                backgroundColor: getAnomalyTypeColor(anomaly.anomaly_type)
                              }}
                            ></div>
                          </div>
                          <span>{(anomaly.severity_score * 100).toFixed(1)}%</span>
                        </div>
                        
                        <div className="metric">
                          <span>Confidence:</span>
                          <span className="confidence-value">
                            {(anomaly.confidence * 100).toFixed(1)}%
                          </span>
                        </div>
                      </div>

                      {anomaly.supporting_indicators && Object.keys(anomaly.supporting_indicators).length > 0 && (
                        <div className="supporting-indicators">
                          <h4>Supporting Indicators:</h4>
                          <div className="indicators-grid">
                            {Object.entries(anomaly.supporting_indicators).map(([key, value]) => (
                              <div key={key} className="indicator-item">
                                <span className="indicator-name">{key.replace('_', ' ')}:</span>
                                <span className="indicator-value">
                                  {typeof value === 'number' ? value.toFixed(2) : value}
                                </span>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </>
      )}

      <style jsx>{`
        .chart-container {
          height: 400px;
          margin: 1rem 0;
          position: relative;
        }
        
        .chart-legend {
          margin-top: 1rem;
          padding: 1rem;
          background: #f8f9fa;
          border-radius: 8px;
        }
        
        .chart-legend h4 {
          margin: 0 0 0.5rem 0;
          color: #333;
          font-size: 0.9rem;
        }
        
        .legend-items {
          display: flex;
          flex-wrap: wrap;
          gap: 1rem;
        }
        
        .legend-item {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          font-size: 0.8rem;
        }
        
        .legend-color {
          width: 12px;
          height: 12px;
          border-radius: 50%;
          border: 2px solid #fff;
          box-shadow: 0 0 0 1px rgba(0,0,0,0.1);
        }
        
        .methods-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 0.5rem;
          margin-top: 0.5rem;
        }
        
        .method-checkbox {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          cursor: pointer;
        }
        
        .anomalies-list {
          display: grid;
          gap: 1rem;
        }
        
        .anomaly-card {
          border: 1px solid #ddd;
          border-radius: 8px;
          padding: 1rem;
          background: #f8f9fa;
        }
        
        .anomaly-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 1rem;
        }
        
        .anomaly-type {
          display: flex;
          align-items: center;
          gap: 0.5rem;
        }
        
        .anomaly-icon {
          font-size: 1.2rem;
        }
        
        .anomaly-type-label {
          font-weight: bold;
          font-size: 0.9rem;
        }
        
        .anomaly-date {
          color: #666;
          font-size: 0.9rem;
        }
        
        .anomaly-description {
          margin-bottom: 1rem;
          color: #333;
        }
        
        .anomaly-metrics {
          display: grid;
          gap: 0.75rem;
          margin-bottom: 1rem;
        }
        
        .metric {
          display: flex;
          align-items: center;
          gap: 1rem;
        }
        
        .severity-bar {
          flex: 1;
          height: 8px;
          background: #e9ecef;
          border-radius: 4px;
          overflow: hidden;
        }
        
        .severity-fill {
          height: 100%;
          transition: width 0.3s ease;
        }
        
        .confidence-value {
          font-weight: bold;
          color: #667eea;
        }
        
        .supporting-indicators h4 {
          margin-bottom: 0.5rem;
          color: #333;
          font-size: 0.9rem;
        }
        
        .indicators-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
          gap: 0.5rem;
        }
        
        .indicator-item {
          display: flex;
          flex-direction: column;
          gap: 0.25rem;
          font-size: 0.8rem;
        }
        
        .indicator-name {
          color: #666;
          text-transform: capitalize;
        }
        
        .indicator-value {
          font-weight: bold;
          color: #333;
        }
      `}</style>
    </div>
  );
};

export default AnomalyDetection;