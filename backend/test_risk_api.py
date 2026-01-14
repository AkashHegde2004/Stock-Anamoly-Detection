#!/usr/bin/env python3
"""
Test script for Risk Analysis API
"""

import requests
import json
from datetime import datetime, timedelta

def test_risk_api():
    """Test the risk analysis API endpoint"""
    
    # API endpoint
    base_url = "http://localhost:8000"
    
    # Test data
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=365)  # 1 year of data
    
    test_request = {
        "ticker": "RELIANCE.NS",
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat()
    }
    
    print("Testing Risk Analysis API...")
    print(f"Request: {json.dumps(test_request, indent=2)}")
    
    try:
        # Test risk analysis endpoint
        response = requests.post(
            f"{base_url}/api/risk/analyze",
            json=test_request,
            timeout=60
        )
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ SUCCESS!")
            print(f"Analysis period: {data.get('period', {}).get('total_days', 'N/A')} days")
            
            risk_metrics = data.get('risk_metrics', {})
            print(f"Volatility: {risk_metrics.get('volatility', 'N/A'):.2f}%")
            print(f"Max Drawdown: {risk_metrics.get('max_drawdown', 'N/A'):.2f}%")
            print(f"Sharpe Ratio: {risk_metrics.get('sharpe_ratio', 'N/A'):.2f}")
            print(f"VaR (95%): {risk_metrics.get('var_95', 'N/A'):.2f}%")
            
        else:
            print("❌ FAILED!")
            print(f"Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ REQUEST FAILED: {e}")
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    test_risk_api()