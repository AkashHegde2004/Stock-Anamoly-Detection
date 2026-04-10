#!/usr/bin/env python3
"""
Simple test for TwelveData with basic stocks
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timedelta
from services.data_fetcher import StockDataFetcher
from dotenv import load_dotenv
import logging
import time

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def test_simple_stock():
    """Test with a simple US stock that should work on free tier"""
    
    # Initialize fetcher
    fetcher = StockDataFetcher()
    
    # Use recent historical dates
    end_date = datetime(2024, 12, 31)
    start_date = datetime(2024, 12, 20)  # Shorter period
    
    print("=" * 60)
    print("TESTING SIMPLE STOCK DATA")
    print("=" * 60)
    print(f"Testing period: {start_date.date()} to {end_date.date()}")
    print("-" * 60)
    
    # Test with AAPL (should work on free tier)
    ticker = 'AAPL'
    
    print(f"\n🔍 TESTING {ticker}")
    print("-" * 30)
    
    try:
        # Wait a bit to avoid rate limiting
        time.sleep(2)
        
        # Test stock info first (simpler call)
        print("1. Testing stock info...")
        info = fetcher.get_stock_info(ticker)
        print(f"   🏢 Company: {info.get('name', 'Unknown')}")
        print(f"   🏛️ Exchange: {info.get('exchange', 'Unknown')}")
        print(f"   💱 Currency: {info.get('currency', 'Unknown')}")
        print(f"   💰 Current Price: ${info.get('current_price', 0):.2f}")
        
        if info.get('current_price', 0) > 0:
            print("   ✅ SUCCESS: Got real stock info from TwelveData!")
        else:
            print("   ⚠️ Using mock stock info")
        
        # Wait before next call
        time.sleep(2)
        
        # Test historical data
        print("\n2. Testing historical data...")
        data = fetcher.fetch_stock_data(ticker, start_date, end_date)
        
        if data is not None and not data.empty:
            actual_source = "MOCK DATA" if fetcher.use_mock_data else "REAL DATA"
            print(f"   📈 Data Source: {actual_source}")
            print(f"   📅 Data Points: {len(data)}")
            print(f"   📆 Date Range: {data.index[0].date()} to {data.index[-1].date()}")
            print(f"   💰 Latest Close: ${data['Close'].iloc[-1]:.2f}")
            
            if not fetcher.use_mock_data:
                print("   ✅ SUCCESS: Got real historical data from TwelveData!")
            else:
                print("   ⚠️ Using mock historical data")
        else:
            print(f"   ❌ Failed to fetch data for {ticker}")
                
    except Exception as e:
        print(f"   ❌ Error testing {ticker}: {str(e)}")
    
    print("\n" + "=" * 60)
    print("SIMPLE STOCK TEST COMPLETED")
    print("=" * 60)

if __name__ == "__main__":
    test_simple_stock()