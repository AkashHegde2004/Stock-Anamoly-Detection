#!/usr/bin/env python3

from services.data_fetcher import StockDataFetcher
from datetime import datetime, timedelta

def test_updated_fetcher():
    fetcher = StockDataFetcher()
    
    # Test with RELIANCE.NS
    ticker = 'RELIANCE.NS'
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    print(f"Testing updated fetcher with {ticker}")
    print(f"Date range: {start_date.date()} to {end_date.date()}")
    
    data = fetcher.fetch_stock_data(ticker, start_date, end_date)
    
    if data is not None and not data.empty:
        print(f"✅ SUCCESS: Got {len(data)} data points")
        print(f"Latest close price: ₹{data['Close'].iloc[-1]:.2f}")
        print(f"Price range: ₹{data['Close'].min():.2f} - ₹{data['Close'].max():.2f}")
        print(f"Using mock data: {fetcher.is_using_mock_data()}")
        
        # Test stock info
        info = fetcher.get_stock_info(ticker)
        print(f"Company: {info.get('company_name', 'Unknown')}")
        print(f"Sector: {info.get('sector', 'Unknown')}")
        
        # Show first few rows
        print("\nFirst 5 data points:")
        print(data.head())
        
    else:
        print("❌ FAILED: No data returned")

if __name__ == "__main__":
    test_updated_fetcher()