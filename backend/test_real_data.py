#!/usr/bin/env python3
"""
Test script for real data fetching with historical dates
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timedelta
from services.data_fetcher import StockDataFetcher
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def test_real_data():
    """Test with historical dates that should have real data"""
    
    # Initialize fetcher
    fetcher = StockDataFetcher()
    
    # Use historical dates (2024)
    end_date = datetime(2024, 12, 31)
    start_date = datetime(2024, 12, 1)
    
    print("=" * 80)
    print("TESTING REAL DATA FETCHING")
    print("=" * 80)
    print(f"Testing period: {start_date.date()} to {end_date.date()}")
    print("-" * 80)
    
    # Test a few stocks
    test_stocks = [
        'RELIANCE.NS',  # Indian stock
        'AAPL',         # US stock
    ]
    
    for ticker in test_stocks:
        print(f"\n🔍 TESTING {ticker}")
        print("-" * 40)
        
        try:
            # Fetch data
            data = fetcher.fetch_stock_data(ticker, start_date, end_date)
            
            if data is not None and not data.empty:
                actual_source = "MOCK DATA" if fetcher.use_mock_data else "REAL DATA"
                print(f"   📈 Data Source: {actual_source}")
                print(f"   📅 Data Points: {len(data)}")
                print(f"   📆 Date Range: {data.index[0].date()} to {data.index[-1].date()}")
                print(f"   💰 Latest Close: ${data['Close'].iloc[-1]:.2f}")
                print(f"   📊 Columns: {list(data.columns)}")
                
                if not fetcher.use_mock_data:
                    print("   ✅ SUCCESS: Got real data!")
                else:
                    print("   ⚠️ Using mock data")
                
            else:
                print(f"   ❌ Failed to fetch data for {ticker}")
                
        except Exception as e:
            print(f"   ❌ Error testing {ticker}: {str(e)}")

if __name__ == "__main__":
    test_real_data()