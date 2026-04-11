#!/usr/bin/env python3
"""
Test script for Risk Analysis LLM Insights API
"""

import requests
import json
from datetime import datetime, timedelta

def test_risk_llm_insights_api():
    """Test the risk analysis LLM insights API endpoint"""
    
    # API endpoint
    base_url = "http://localhost:8000"
    
    # Test data - first get risk analysis data
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=180)  # 6 months of data
    
    risk_request = {
        "ticker": "RELIANCE.NS",
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat()
    }
    
    print("Testing Risk Analysis LLM Insights API...")
    print(f"First getting risk analysis data for: {risk_request['ticker']}")
    
    try:
        # First get risk analysis data
        risk_response = requests.post(
            f"{base_url}/api/risk/analyze",
            json=risk_request,
            timeout=60
        )
        
        if risk_response.status_code != 200:
            print(f"[ERROR] Failed to get risk analysis: {risk_response.status_code}")
            print(f"Error: {risk_response.text}")
            return
        
        risk_data = risk_response.json()
        print(f"[OK] Got risk analysis data")
        
        # Now test LLM insights
        llm_request = {
            "ticker": "RELIANCE.NS",
            "risk_data": risk_data
        }
        
        print(f"\\nTesting LLM insights endpoint...")
        
        llm_response = requests.post(
            f"{base_url}/api/risk/llm-insights",
            json=llm_request,
            timeout=60
        )
        
        print(f"Response Status: {llm_response.status_code}")
        
        if llm_response.status_code == 200:
            data = llm_response.json()
            print("[OK] SUCCESS!")
            print(f"Ticker: {data.get('ticker', 'N/A')}")
            print(f"Generated at: {data.get('generated_at', 'N/A')}")
            
            insights = data.get('insights', {})
            if insights:
                print(f"\\nLLM Insights:")
                print(f"Risk Analysis: {insights.get('risk_analysis', 'N/A')[:100]}...")
                print(f"Future Outlook: {insights.get('future_outlook', 'N/A')[:100]}...")
                print(f"Investment Action: {insights.get('investment_action', 'N/A')}")
                print(f"Confidence Level: {insights.get('confidence_level', 'N/A')}%")
            else:
                print("[WARN] No insights in response")
            
        else:
            print("[FAILED] ERROR: {llm_response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] REQUEST FAILED: {e}")
    except Exception as e:
        print(f"[ERROR] ERROR: {e}")

if __name__ == "__main__":
    test_risk_llm_insights_api()