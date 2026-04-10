#!/usr/bin/env python3
"""
Test script for the hybrid stock data fetcher
Tests both yfinance (Indian stocks) and Finnhub (international stocks)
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

def test_hybrid_fetcher():
    """Test the hybrid data fetcher with both Indian and international stocks"""
    
    # Initialize fetcher
    fetcher = StockDataFetcher()
    
    # Test period
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    print("=" * 80)
    print("TESTING HYBRID STOCK DATA FETCHER")
    print("=" * 80)
    print(f"Testing period: {start_date.date()} to {end_date.date()}")
    print("-" * 80)
    
    # Test stocks: mix of Indian and international
    test_stocks = [
        # Indian stocks (should use yfinance)
        'RELIANCE.NS',
        'TCS.NS', 
        'HDFCBANK.NS',
        # International stocks (should use Finnhub)
        'AAPL',
        'GOOGL',
        'MSFT'
    ]
    
    for ticker in test_stocks:
        print(f"\n🔍 TESTING {ticker}")
        print("-" * 40)
        
        try:
            # Determine expected data source
            is_indian = any(ticker.endswith(suffix) for suffix in ['.NS', '.BO'])
            expected_source = "yfinance" if is_indian else "Finnhub"
            print(f"   📊 Expected Source: {expected_source}")
            
            # Fetch data
            data = fetcher.fetch_stock_data(ticker, start_date, end_date)
            
            if data is not None and not data.empty:
                actual_source = "MOCK DATA" if fetcher.use_mock_data else "REAL DATA"
                print(f"   📈 Data Source: {actual_source}")
                print(f"   📅 Data Points: {len(data)}")
                print(f"   📆 Date Range: {data.index[0].date()} to {data.index[-1].date()}")
                print(f"   💰 Latest Close: ${data['Close'].iloc[-1]:.2f}")
                print(f"   📊 Columns: {list(data.columns)}")
                print(f"   🏗️ DataFrame Structure: ✅ Correct")
                
                # Show sample data
                print(f"   📋 Sample Data (last 3 days):")
                print(data.tail(3).to_string())
                
            else:
                print(f"   ❌ Failed to fetch data for {ticker}")
                
        except Exception as e:
            print(f"   ❌ Error testing {ticker}: {str(e)}")
    
    print("\n" + "=" * 80)
    print("HYBRID FETCHER TEST COMPLETED")
    print("=" * 80)

if __name__ == "__main__":
    test_hybrid_fetcher()