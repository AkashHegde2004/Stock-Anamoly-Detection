#!/usr/bin/env python3
"""
Test script to verify updated stock prices
"""

from services.data_fetcher import StockDataFetcher
from datetime import datetime, timedelta

def test_updated_prices():
    """Test the updated stock prices"""
    
    print("Testing updated stock prices...")
    
    # Initialize data fetcher
    fetcher = StockDataFetcher()
    
    # Clear cache to ensure fresh data
    fetcher.clear_cache()
    
    # Force mock data since Yahoo Finance is having issues
    fetcher.force_mock_data(True)
    
    # Test popular stocks
    test_stocks = [
        'RELIANCE.NS',
        'TCS.NS', 
        'HDFCBANK.NS',
        'INFY.NS',
        'HINDUNILVR.NS'
    ]
    
    # Get date range (last 30 days)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    print(f"\nFetching data from {start_date.date()} to {end_date.date()}")
    print("=" * 60)
    
    for ticker in test_stocks:
        try:
            # Get stock data
            data = fetcher.fetch_stock_data(ticker, start_date, end_date)
            
            if data is not None and not data.empty:
                current_price = data['Close'].iloc[-1]
                previous_price = data['Close'].iloc[-2] if len(data) > 1 else current_price
                change = current_price - previous_price
                change_pct = (change / previous_price * 100) if previous_price != 0 else 0
                
                print(f"{ticker}:")
                print(f"  Current Price: ₹{current_price:.2f}")
                print(f"  Previous Price: ₹{previous_price:.2f}")
                print(f"  Change: ₹{change:.2f} ({change_pct:+.2f}%)")
                print(f"  Data Points: {len(data)}")
                
                # Get stock info
                info = fetcher.get_stock_info(ticker)
                print(f"  Company: {info.get('company_name', 'N/A')}")
                print(f"  Sector: {info.get('sector', 'N/A')}")
                print(f"  Data Source: {info.get('data_source', 'real')}")
                print()
            else:
                print(f"{ticker}: No data available")
                
        except Exception as e:
            print(f"{ticker}: Error - {e}")
    
    # Test latest price method
    print("\nTesting latest price method:")
    print("-" * 40)
    
    for ticker in test_stocks[:3]:  # Test first 3 stocks
        try:
            latest_price = fetcher.get_latest_price(ticker)
            if latest_price:
                print(f"{ticker}: ₹{latest_price:.2f}")
            else:
                print(f"{ticker}: No price available")
        except Exception as e:
            print(f"{ticker}: Error - {e}")
    
    print(f"\nUsing mock data: {fetcher.is_using_mock_data()}")

if __name__ == "__main__":
    test_updated_prices()