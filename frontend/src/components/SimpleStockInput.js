import React, { useState } from 'react';

const SimpleStockInput = ({ value, onChange, placeholder = "Enter stock symbol", className = "form-control" }) => {
  const [showSuggestions, setShowSuggestions] = useState(false);
  
  // Hardcoded stocks for testing
  const testStocks = [
    'AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN', 'NFLX', // US stocks
    'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS' // Indian stocks
  ];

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

  return (
    <div style={{ position: 'relative' }}>
      <input
        type="text"
        value={value}
        onChange={onChange}
        onFocus={() => setShowSuggestions(true)}
        onBlur={() => setTimeout(() => setShowSuggestions(false), 200)}
        className={className}
        placeholder={placeholder}
        autoComplete="off"
      />
      
      {showSuggestions && (
        <div style={{
          position: 'absolute',
          top: '100%',
          left: 0,
          right: 0,
          backgroundColor: 'white',
          border: '2px solid #007bff',
          borderRadius: '8px',
          boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
          zIndex: 1000,
          maxHeight: '300px',
          overflowY: 'auto'
        }}>
          <div style={{
            padding: '10px',
            backgroundColor: '#007bff',
            color: 'white',
            fontWeight: 'bold'
          }}>
            🧪 TEST STOCKS - Both US & Indian Should Show
          </div>
          
          <div style={{ padding: '5px', backgroundColor: '#e3f2fd', fontSize: '0.9rem' }}>
            🇺🇸 US Stocks
          </div>
          {['AAPL', 'MSFT', 'GOOGL', 'TSLA'].map(stock => (
            <div
              key={stock}
              style={{
                padding: '10px',
                borderBottom: '1px solid #eee',
                cursor: 'pointer',
                backgroundColor: '#f0f8ff'
              }}
              onClick={() => handleStockSelect(stock)}
              onMouseEnter={(e) => e.target.style.backgroundColor = '#e3f2fd'}
              onMouseLeave={(e) => e.target.style.backgroundColor = '#f0f8ff'}
            >
              <strong style={{ color: '#28a745' }}>{stock}</strong> - US Stock
            </div>
          ))}
          
          <div style={{ padding: '5px', backgroundColor: '#fff3e0', fontSize: '0.9rem' }}>
            🇮🇳 Indian Stocks
          </div>
          {['RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS'].map(stock => (
            <div
              key={stock}
              style={{
                padding: '10px',
                borderBottom: '1px solid #eee',
                cursor: 'pointer',
                backgroundColor: '#fff8e1'
              }}
              onClick={() => handleStockSelect(stock)}
              onMouseEnter={(e) => e.target.style.backgroundColor = '#fff3e0'}
              onMouseLeave={(e) => e.target.style.backgroundColor = '#fff8e1'}
            >
              <strong style={{ color: '#ff9800' }}>{stock}</strong> - Indian Stock
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default SimpleStockInput;