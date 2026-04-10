#!/usr/bin/env python3
"""
Test script for enhanced Yahoo Finance data fetching
"""

from services.data_fetcher import StockDataFetcher
from datetime import datetime, timedelta
import logging

# Set up logging to see detailed information
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_enhanced_fetching():
    """Test the enhanced data fetching capabilities"""
    
    print("=" * 80)
    print("TESTING ENHANCED YAHOO FINANCE DATA FETCHING")
    print("=" * 80)
    
    # Initialize enhanced data fetcher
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
    
    # Get date range (last 3 months for better chance of data)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    
    print(f"\nTesting period: {start_date.date()} to {end_date.date()}")
    print("Forcing real data fetching (no mock data fallback unless absolutely necessary)")
    print("-" * 80)
    
    results = {}
    
    for ticker in test_stocks:
        print(f"\n🔍 TESTING {ticker}")
        print("-" * 40)
        
        try:
            # Test enhanced data fetching
            print("1. Testing enhanced stock data fetching...")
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
                data_source = "REAL DATA ✅" if is_real_data else "MOCK DATA ⚠️"
                
                print(f"   📊 Data Source: {data_source}")
                print(f"   📈 Current Price: ₹{current_price:.2f}")
                print(f"   📉 Previous Price: ₹{previous_price:.2f}")
                print(f"   🔄 Change: ₹{change:.2f} ({change_pct:+.2f}%)")
                print(f"   📅 Data Points: {len(data)}")
                print(f"   📆 Date Range: {data.index[0].date()} to {data.index[-1].date()}")
                
                results[ticker] = {
                    'data_fetched': True,
                    'is_real_data': is_real_data,
                    'current_price': current_price,
                    'data_points': len(data)
                }
            else:
                print("   ❌ No data fetched")
                results[ticker] = {'data_fetched': False}
            
            # Test stock info fetching
            print("\\n2. Testing enhanced stock info fetching...")
            info = fetcher.get_stock_info(ticker, force_real_data=True)
            
            if info:
                is_real_info = info.get('data_source') == 'yahoo_finance'
                info_source = "REAL INFO ✅" if is_real_info else "MOCK INFO ⚠️"
                
                print(f"   ℹ️ Info Source: {info_source}")
                print(f"   🏢 Company: {info.get('company_name', 'N/A')}")
                print(f"   🏭 Sector: {info.get('sector', 'N/A')}")
                print(f"   💰 Market Cap: ₹{info.get('market_cap', 0):,}")
                
                if 'current_price' in info and info['current_price']:
                    print(f"   💵 Current Price (from info): ₹{info['current_price']:.2f}")
                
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
    print("SUMMARY RESULTS")
    print("=" * 80)
    
    real_data_count = 0
    total_tested = len(test_stocks)
    
    for ticker, result in results.items():
        if result.get('data_fetched'):
            status = "✅ REAL DATA" if result.get('is_real_data') else "⚠️ MOCK DATA"
            price = f"₹{result.get('current_price', 0):.2f}" if result.get('current_price') else "N/A"
            print(f"{ticker:15} | {status:12} | Price: {price:10} | Points: {result.get('data_points', 0):3}")
            
            if result.get('is_real_data'):
                real_data_count += 1
        else:
            print(f"{ticker:15} | ❌ FAILED    | No data available")
    
    print("-" * 80)
    print(f"Real Data Success Rate: {real_data_count}/{total_tested} ({real_data_count/total_tested*100:.1f}%)")
    
    if real_data_count > 0:
        print("\\n🎉 SUCCESS! Enhanced fetching is working - getting real Yahoo Finance data!")
    else:
        print("\\n⚠️ All attempts resulted in mock data. Yahoo Finance might be temporarily unavailable.")
        print("   The enhanced retry mechanisms are in place and will work when Yahoo Finance is accessible.")

if __name__ == "__main__":
    test_enhanced_fetching()