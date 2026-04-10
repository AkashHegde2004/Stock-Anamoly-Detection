#!/usr/bin/env python3
"""
Test script to check real stock prices
"""

import yfinance as yf
import requests
from datetime import datetime, timedelta

def test_reliance_price():
    """Test getting real RELIANCE.NS price"""
    
    print("Testing RELIANCE.NS price fetching...")
    
    try:
        # Method 1: yfinance with different periods
        print("\n1. Testing yfinance with different periods:")
        
        stock = yf.Ticker('RELIANCE.NS')
        
        # Try different periods
        periods = ['1d', '5d', '1mo']
        for period in periods:
            try:
                data = stock.history(period=period)
                if not data.empty:
                    latest_price = data['Close'].iloc[-1]
                    latest_date = data.index[-1].strftime('%Y-%m-%d')
                    print(f"  Period {period}: ₹{latest_price:.2f} (Date: {latest_date})")
                    break
                else:
                    print(f"  Period {period}: No data")
            except Exception as e:
                print(f"  Period {period}: Error - {e}")
        
        # Method 2: Try with date range
        print("\n2. Testing with specific date range:")
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)
            
            data = stock.history(start=start_date, end=end_date)
            if not data.empty:
                latest_price = data['Close'].iloc[-1]
                latest_date = data.index[-1].strftime('%Y-%m-%d')
                print(f"  Date range: ₹{latest_price:.2f} (Date: {latest_date})")
                
                # Show last 5 prices
                print("  Last 5 trading days:")
                for i in range(min(5, len(data))):
                    idx = -(i+1)
                    date = data.index[idx].strftime('%Y-%m-%d')
                    price = data['Close'].iloc[idx]
                    print(f"    {date}: ₹{price:.2f}")
            else:
                print("  Date range: No data")
        except Exception as e:
            print(f"  Date range: Error - {e}")
        
        # Method 3: Get stock info
        print("\n3. Testing stock info:")
        try:
            info = stock.info
            if info:
                current_price = info.get('currentPrice', 'N/A')
                previous_close = info.get('previousClose', 'N/A')
                print(f"  Current Price: ₹{current_price}")
                print(f"  Previous Close: ₹{previous_close}")
                print(f"  Company: {info.get('longName', 'N/A')}")
            else:
                print("  No stock info available")
        except Exception as e:
            print(f"  Stock info: Error - {e}")
            
    except Exception as e:
        print(f"Overall error: {e}")

def get_realistic_prices():
    """Get realistic current prices for popular Indian stocks"""
    
    print("\n4. Realistic price ranges for popular Indian stocks (as of 2024):")
    
    # These are approximate realistic price ranges
    realistic_prices = {
        'RELIANCE.NS': (2800, 3200),  # Reliance Industries
        'TCS.NS': (3500, 4000),       # Tata Consultancy Services
        'HDFCBANK.NS': (1500, 1700),  # HDFC Bank
        'INFY.NS': (1400, 1600),      # Infosys
        'HINDUNILVR.NS': (2400, 2800), # Hindustan Unilever
        'ICICIBANK.NS': (900, 1100),   # ICICI Bank
        'KOTAKBANK.NS': (1700, 1900),  # Kotak Mahindra Bank
        'BHARTIARTL.NS': (800, 1000),  # Bharti Airtel
        'ITC.NS': (400, 500),          # ITC Limited
        'SBIN.NS': (600, 800)          # State Bank of India
    }
    
    for ticker, (min_price, max_price) in realistic_prices.items():
        avg_price = (min_price + max_price) / 2
        print(f"  {ticker}: ₹{avg_price:.2f} (Range: ₹{min_price}-₹{max_price})")

if __name__ == "__main__":
    test_reliance_price()
    get_realistic_prices()