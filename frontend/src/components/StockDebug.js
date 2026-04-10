import React from 'react';
import { DEFAULT_STOCKS } from '../config/api';

const StockDebug = () => {
  const indianStocks = DEFAULT_STOCKS.filter(stock => stock.includes('.NS') || stock.includes('.BO'));
  const usStocks = DEFAULT_STOCKS.filter(stock => !stock.includes('.NS') && !stock.includes('.BO'));

  return (
    <div style={{ padding: '20px', backgroundColor: '#f8f9fa', margin: '20px', borderRadius: '8px' }}>
      <h4>🔍 Stock Debug Information</h4>
      
      <div style={{ marginBottom: '20px' }}>
        <strong>Total DEFAULT_STOCKS:</strong> {DEFAULT_STOCKS.length}
      </div>
      
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
        <div>
          <h5>🇮🇳 Indian Stocks ({indianStocks.length})</h5>
          <div style={{ maxHeight: '200px', overflowY: 'auto', fontSize: '0.9rem' }}>
            {indianStocks.map(stock => (
              <div key={stock} style={{ padding: '2px 0' }}>{stock}</div>
            ))}
          </div>
        </div>
        
        <div>
          <h5>🇺🇸 US Stocks ({usStocks.length})</h5>
          <div style={{ maxHeight: '200px', overflowY: 'auto', fontSize: '0.9rem' }}>
            {usStocks.map(stock => (
              <div key={stock} style={{ padding: '2px 0' }}>{stock}</div>
            ))}
          </div>
        </div>
      </div>
      
      <div style={{ marginTop: '20px', fontSize: '0.8rem', color: '#666' }}>
        <strong>Sample US Stocks:</strong> {usStocks.slice(0, 5).join(', ')}
      </div>
    </div>
  );
};

export default StockDebug;