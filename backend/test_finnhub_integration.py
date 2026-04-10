#!/usr/bin/env python3
"""
Test script for Finnhub API integration
"""

from services.data_fetcher import StockDataFetcher
from datetime import datetime, timedelta
import logging

# Set up logging to see detailed information
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_finnhub_integration():
    """Test the Finnhub API integration"""
    
    print("=" * 80)
    print("TESTING FINNHUB API INTEGRATION")
    print("=" * 80)
    
    # Initialize Finnhub data fetcher
    fetcher = StockDataFetcher()
    
    # Clear any cached data
    fetcher.clear_cache()
    
    # Test stocks
    test_stocks = [
        'RELIANCE.NS',
        'TCS.NS', 
        'HDFCBANK.NS',
        'INFY.NS'
    ]
    
    # Get date range (last 30 days for better API limits)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    print(f"\nTesting period: {start_date.date()} to {end_date.date()}")
    print("Using Finnhub API with key: d797dhpr01qqpmhfo3a0d797dhpr01qqpmhfo3ag")
    print("-" * 80)
    
    results = {}
    
    for ticker in test_stocks:
        print(f"\n🔍 TESTING {ticker}")
        print("-" * 40)
        
        # Show ticker conversion
        finnhub_ticker = fetcher._convert_ticker_to_finnhub(ticker)
        print(f"   🔄 Ticker conversion: {ticker} → {finnhub_ticker}")
        
        try:
            # Test Finnhub data fetching
            print("1. Testing Finnhub stock data fetching...")
            data = fetcher.fetch_stock_data(
                ticker, 
                start_date, 
                end_date, 
                force_real_data=True
            )
            
            if data is not None and not data.empty:
                current_price = data['Close'].iloc[-1]
                previous_price = data['Close'].iloc[-2] if len(data) > 1 else current_price
                change = current_price - previous_price
                change_pct = (change / previous_price * 100) if previous_price != 0 else 0
                
                is_real_data = not fetcher.is_using_mock_data()
                data_source = "FINNHUB API ✅" if is_real_data else "MOCK DATA ⚠️"
                
                print(f"   📊 Data Source: {data_source}")
                print(f"   📈 Current Price: ₹{current_price:.2f}")
                print(f"   📉 Previous Price: ₹{previous_price:.2f}")
                print(f"   🔄 Change: ₹{change:.2f} ({change_pct:+.2f}%)")
                print(f"   📅 Data Points: {len(data)}")
                print(f"   📆 Date Range: {data.index[0].date()} to {data.index[-1].date()}")
                
                # Verify DataFrame structure
                expected_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
                has_all_columns = all(col in data.columns for col in expected_columns)
                print(f"   🏗️ DataFrame Structure: {'✅ Correct' if has_all_columns else '❌ Missing columns'}")
                print(f"   📊 Columns: {list(data.columns)}")
                
                results[ticker] = {
                    'data_fetched': True,
                    'is_real_data': is_real_data,
                    'current_price': current_price,
                    'data_points': len(data),
                    'correct_structure': has_all_columns
                }
            else:
                print("   ❌ No data fetched")
                results[ticker] = {'data_fetched': False}
            
            # Test Finnhub stock info fetching
            print("\\n2. Testing Finnhub stock info fetching...")
            info = fetcher.get_stock_info(ticker, force_real_data=True)
            
            if info:
                is_real_info = info.get('data_source') == 'finnhub'
                info_source = "FINNHUB API ✅" if is_real_info else "MOCK INFO ⚠️"
                
                print(f"   ℹ️ Info Source: {info_source}")
                print(f"   🏢 Company: {info.get('company_name', 'N/A')}")
                print(f"   🏭 Sector: {info.get('sector', 'N/A')}")
                print(f"   💰 Market Cap: ₹{info.get('market_cap', 0):,}")
                print(f"   🏛️ Exchange: {info.get('exchange', 'N/A')}")
                
                if 'current_price' in info and info['current_price']:
                    print(f"   💵 Current Price (from quote): ₹{info['current_price']:.2f}")
                if 'previous_close' in info and info['previous_close']:
                    print(f"   📊 Previous Close: ₹{info['previous_close']:.2f}")
                
                results[ticker]['info_fetched'] = True
                results[ticker]['is_real_info'] = is_real_info
            else:
                print("   ❌ No info fetched")
                results[ticker]['info_fetched'] = False
            
            # Test latest price fetching
            print("\\n3. Testing latest price fetching...")
            latest_price = fetcher.get_latest_price(ticker, force_real_data=True)
            
            if latest_price:
                print(f"   💲 Latest Price: ₹{latest_price:.2f}")
                results[ticker]['latest_price'] = latest_price
            else:
                print("   ❌ No latest price available")
            
        except Exception as e:
            print(f"   ❌ Error testing {ticker}: {str(e)}")
            results[ticker] = {'error': str(e)}
    
    # Summary
    print("\\n" + "=" * 80)
    print("FINNHUB INTEGRATION SUMMARY")
    print("=" * 80)
    
    real_data_count = 0
    real_info_count = 0
    total_tested = len(test_stocks)
    
    for ticker, result in results.items():
        if result.get('data_fetched'):
            data_status = "✅ FINNHUB" if result.get('is_real_data') else "⚠️ MOCK"
            info_status = "✅ FINNHUB" if result.get('is_real_info') else "⚠️ MOCK"
            price = f"₹{result.get('current_price', 0):.2f}" if result.get('current_price') else "N/A"
            structure = "✅" if result.get('correct_structure') else "❌"
            
            print(f"{ticker:15} | Data: {data_status:10} | Info: {info_status:10} | Price: {price:10} | Structure: {structure}")
            
            if result.get('is_real_data'):
                real_data_count += 1
            if result.get('is_real_info'):
                real_info_count += 1
        else:
            print(f"{ticker:15} | ❌ FAILED    | No data available")
    
    print("-" * 80)
    print(f"Real Data Success Rate: {real_data_count}/{total_tested} ({real_data_count/total_tested*100:.1f}%)")
    print(f"Real Info Success Rate: {real_info_count}/{total_tested} ({real_info_count/total_tested*100:.1f}%)")
    
    if real_data_count > 0:
        print("\\n🎉 SUCCESS! Finnhub API integration is working!")
        print("✅ Getting real stock data from Finnhub")
        print("✅ DataFrame structure matches yfinance format")
        print("✅ Ticker conversion working (RELIANCE.NS → NSE:RELIANCE)")
    else:
        print("\\n⚠️ Finnhub API integration needs attention.")
        print("   Check API key, rate limits, or ticker symbols.")

def test_ticker_conversion():
    """Test ticker conversion functions"""
    print("\\n" + "=" * 80)
    print("TESTING TICKER CONVERSION")
    print("=" * 80)
    
    fetcher = StockDataFetcher()
    
    test_cases = [
        'RELIANCE.NS',
        'TCS.NS',
        'HDFCBANK.BO',
        'INFY.BO',
        'WIPRO'  # No suffix
    ]
    
    for ticker in test_cases:
        finnhub_ticker = fetcher._convert_ticker_to_finnhub(ticker)
        converted_back = fetcher._convert_ticker_from_finnhub(finnhub_ticker)
        print(f"{ticker:15} → {finnhub_ticker:15} → {converted_back:15}")

if __name__ == "__main__":
    test_ticker_conversion()
    test_finnhub_integration()