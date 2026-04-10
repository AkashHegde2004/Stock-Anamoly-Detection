import React, { useState } from 'react';
import { DEFAULT_STOCKS } from '../config/api';

const StockInput = ({ 
  value, 
  onChange, 
  placeholder = "e.g., RELIANCE.NS or AAPL", 
  className = "form-control"
}) => {
  const [showSuggestions, setShowSuggestions] = useState(false);

  const handleInputChange = (e) => {
    onChange(e);
  };

  const handleStockSelect = (stock) => {
    const syntheticEvent = {
      target: {
        name: 'ticker',
        value: stock
      }
    };
    onChange(syntheticEvent);
    setShowSuggestions(false);
  };

  const getStockDisplayName = (stock) => {
    const stockNames = {
      // Indian Stocks
      'RELIANCE.NS': 'Reliance Industries',
      'TCS.NS': 'Tata Consultancy Services',
      'HDFCBANK.NS': 'HDFC Bank',
      'INFY.NS': 'Infosys',
      'HINDUNILVR.NS': 'Hindustan Unilever',
      'ICICIBANK.NS': 'ICICI Bank',
      'KOTAKBANK.NS': 'Kotak Mahindra Bank',
      'BHARTIARTL.NS': 'Bharti Airtel',
      'ITC.NS': 'ITC Limited',
      'SBIN.NS': 'State Bank of India',
      'LT.NS': 'Larsen & Toubro',
      'ASIANPAINT.NS': 'Asian Paints',
      'MARUTI.NS': 'Maruti Suzuki',
      'AXISBANK.NS': 'Axis Bank',
      'WIPRO.NS': 'Wipro',
      'ULTRACEMCO.NS': 'UltraTech Cement',
      'NESTLEIND.NS': 'Nestle India',
      'BAJFINANCE.NS': 'Bajaj Finance',
      'HCLTECH.NS': 'HCL Technologies',
      'POWERGRID.NS': 'Power Grid Corporation',
      
      // US Stocks
      'AAPL': 'Apple Inc.',
      'MSFT': 'Microsoft Corporation',
      'GOOGL': 'Alphabet Inc. (Google)',
      'AMZN': 'Amazon.com Inc.',
      'TSLA': 'Tesla Inc.',
      'META': 'Meta Platforms (Facebook)',
      'NVDA': 'NVIDIA Corporation',
      'NFLX': 'Netflix Inc.',
      'AMD': 'Advanced Micro Devices',
      'INTC': 'Intel Corporation',
      'CRM': 'Salesforce Inc.',
      'ORCL': 'Oracle Corporation',
      'ADBE': 'Adobe Inc.',
      'PYPL': 'PayPal Holdings',
      'UBER': 'Uber Technologies',
      'SPOT': 'Spotify Technology',
      'ZOOM': 'Zoom Video Communications',
      'SQ': 'Block Inc. (Square)',
      'SHOP': 'Shopify Inc.',
      'TWTR': 'Twitter Inc.'
    };
    
    return stockNames[stock] || stock;
  };

  const getFilteredStocks = () => {
    if (!value) return DEFAULT_STOCKS;
    return DEFAULT_STOCKS.filter(stock => 
      stock.toLowerCase().includes(value.toLowerCase()) ||
      getStockDisplayName(stock).toLowerCase().includes(value.toLowerCase())
    );
  };

  const filteredStocks = getFilteredStocks();
  const indianStocks = filteredStocks.filter(stock => stock.includes('.NS') || stock.includes('.BO'));
  const usStocks = filteredStocks.filter(stock => !stock.includes('.NS') && !stock.includes('.BO'));

  // Debug logging removed for production

  return (
    <div style={{ position: 'relative' }}>
      <input
        type="text"
        value={value}
        onChange={handleInputChange}
        onFocus={() => setShowSuggestions(true)}
        onBlur={() => setTimeout(() => setShowSuggestions(false), 200)}
        className={className}
        placeholder={placeholder}
        autoComplete="off"
      />
      
      {showSuggestions && (
        <div 
          style={{
            position: 'absolute',
            top: '100%',
            left: 0,
            right: 0,
            backgroundColor: 'white',
            border: '1px solid #ddd',
            borderRadius: '8px',
            boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
            zIndex: 1000,
            maxHeight: '400px',
            overflowY: 'auto'
          }}
        >
          {/* Indian Stocks Section */}
          {indianStocks.length > 0 && (
            <>
              <div style={{
                padding: '0.75rem 1rem',
                backgroundColor: '#f8f9fa',
                borderBottom: '1px solid #eee',
                fontSize: '0.85rem',
                fontWeight: '600',
                color: '#666'
              }}>
                🇮🇳 Indian Stocks (NSE)
              </div>
              {indianStocks.slice(0, 8).map(stock => (
                <div
                  key={stock}
                  style={{
                    padding: '0.75rem 1rem',
                    borderBottom: '1px solid #f0f0f0',
                    cursor: 'pointer',
                    transition: 'background-color 0.2s ease'
                  }}
                  onClick={() => handleStockSelect(stock)}
                  onMouseEnter={(e) => e.target.style.backgroundColor = '#f8f9fa'}
                  onMouseLeave={(e) => e.target.style.backgroundColor = 'white'}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontWeight: '600', color: '#007bff' }}>{stock}</span>
                    <small style={{ color: '#666' }}>{getStockDisplayName(stock)}</small>
                  </div>
                </div>
              ))}
            </>
          )}
          
          {/* US Stocks Section */}
          {usStocks.length > 0 && (
            <>
              <div style={{
                padding: '0.75rem 1rem',
                backgroundColor: '#f8f9fa',
                borderBottom: '1px solid #eee',
                fontSize: '0.85rem',
                fontWeight: '600',
                color: '#666'
              }}>
                🇺🇸 US Stocks
              </div>
              {usStocks.slice(0, 12).map(stock => (
                <div
                  key={stock}
                  style={{
                    padding: '0.75rem 1rem',
                    borderBottom: '1px solid #f0f0f0',
                    cursor: 'pointer',
                    transition: 'background-color 0.2s ease'
                  }}
                  onClick={() => handleStockSelect(stock)}
                  onMouseEnter={(e) => e.target.style.backgroundColor = '#f8f9fa'}
                  onMouseLeave={(e) => e.target.style.backgroundColor = 'white'}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontWeight: '600', color: '#28a745' }}>{stock}</span>
                    <small style={{ color: '#666' }}>{getStockDisplayName(stock)}</small>
                  </div>
                </div>
              ))}
            </>
          )}
          
          {getFilteredStocks().length === 0 && value && (
            <div style={{ padding: '1.5rem', textAlign: 'center', color: '#666' }}>
              <small>No stocks found matching "{value}"</small>
              <br />
              <small>Try typing a stock symbol like "AAPL" or "RELIANCE"</small>
            </div>
          )}
        </div>
      )}
      
      {/* Fallback datalist for browsers that don't support the dropdown */}
      <datalist id="stock-suggestions">
        {DEFAULT_STOCKS.map(stock => (
          <option key={stock} value={stock} />
        ))}
      </datalist>
    </div>
  );
};

export default StockInput;