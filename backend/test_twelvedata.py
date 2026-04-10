#!/usr/bin/env python3
"""
Test script for TwelveData API integration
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

def test_twelvedata():
    """Test TwelveData API with both Indian and international stocks"""
    
    # Initialize fetcher
    fetcher = StockDataFetcher()
    
    # Use recent historical dates
    end_date = datetime(2024, 12, 31)
    start_date = datetime(2024, 12, 1)
    
    print("=" * 80)
    print("TESTING TWELVEDATA API INTEGRATION")
    print("=" * 80)
    print(f"Testing period: {start_date.date()} to {end_date.date()}")
    print(f"API Key: {fetcher.api_key}")
    print("-" * 80)
    
    # Test stocks: mix of Indian and international
    test_stocks = [
        'RELIANCE.NS',  # Indian stock
        'TCS.NS',       # Indian stock
        'AAPL',         # US stock
        'GOOGL'         # US stock
    ]
    
    for ticker in test_stocks:
        print(f"\n🔍 TESTING {ticker}")
        print("-" * 40)
        
        try:
            # Test historical data
            print("1. Testing historical data...")
            data = fetcher.fetch_stock_data(ticker, start_date, end_date)
            
            if data is not None and not data.empty:
                actual_source = "MOCK DATA" if fetcher.use_mock_data else "REAL DATA"
                print(f"   📈 Data Source: {actual_source}")
                print(f"   📅 Data Points: {len(data)}")
                print(f"   📆 Date Range: {data.index[0].date()} to {data.index[-1].date()}")
                print(f"   💰 Latest Close: ${data['Close'].iloc[-1]:.2f}")
                print(f"   📊 Columns: {list(data.columns)}")
                
                if not fetcher.use_mock_data:
                    print("   ✅ SUCCESS: Got real data from TwelveData!")
                else:
                    print("   ⚠️ Using mock data")
                    
                # Show sample data
                print("   📋 Sample Data (last 3 days):")
                print(data.tail(3).to_string())
            else:
                print(f"   ❌ Failed to fetch historical data for {ticker}")
            
            # Test stock info
            print("\n2. Testing stock info...")
            info = fetcher.get_stock_info(ticker)
            print(f"   🏢 Company: {info.get('name', 'Unknown')}")
            print(f"   🏛️ Exchange: {info.get('exchange', 'Unknown')}")
            print(f"   💱 Currency: {info.get('currency', 'Unknown')}")
            print(f"   💰 Current Price: ${info.get('current_price', 0):.2f}")
            
            # Test latest price
            print("\n3. Testing latest price...")
            latest_price = fetcher.get_latest_price(ticker)
            print(f"   💲 Latest Price: ${latest_price:.2f}")
                
        except Exception as e:
            print(f"   ❌ Error testing {ticker}: {str(e)}")
    
    print("\n" + "=" * 80)
    print("TWELVEDATA TEST COMPLETED")
    print("=" * 80)

if __name__ == "__main__":
    test_twelvedata()