#!/usr/bin/env python3
"""
Test script to verify price prediction API returns correct current prices
"""

import requests
import json
from datetime import datetime, timedelta

def test_prediction_api():
    """Test the price prediction API to check current prices"""
    
    # API endpoint
    base_url = "http://localhost:8000"
    
    # Test data
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=180)  # 6 months of data
    
    test_request = {
        "ticker": "RELIANCE.NS",
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "prediction_horizon": 7,
        "include_confidence_bands": True
    }
    
    print("Testing Price Prediction API for current price accuracy...")
    print(f"Request: {json.dumps(test_request, indent=2)}")
    
    try:
        # Test price prediction endpoint
        response = requests.post(
            f"{base_url}/api/predictions/predict",
            json=test_request,
            timeout=60
        )
        
        print(f"\\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ SUCCESS!")
            
            # Check current price
            current_price = data.get('current_price', 'N/A')
            print(f"Current Price: ₹{current_price:.2f}")
            
            # Check if price is in realistic range for RELIANCE.NS (₹2800-₹3200)
            if isinstance(current_price, (int, float)):
                if 2800 <= current_price <= 3200:
                    print("✅ Price is in realistic range (₹2800-₹3200)")
                else:
                    print(f"⚠️ Price might be unrealistic. Expected range: ₹2800-₹3200")
            
            # Show prediction details
            predictions = data.get('predictions', [])
            if predictions:
                print(f"\\nPredictions for next {len(predictions)} days:")
                for i, pred in enumerate(predictions[:3]):  # Show first 3
                    date = pred.get('date', 'N/A')
                    price = pred.get('predicted_price', 'N/A')
                    print(f"  Day {i+1} ({date}): ₹{price:.2f}")
            
            # Show model info
            model_info = data.get('model_info', {})
            print(f"\\nModel Info:")
            print(f"  Model Type: {model_info.get('model_type', 'N/A')}")
            print(f"  Training Data Points: {model_info.get('training_data_points', 'N/A')}")
            print(f"  Data Source: {model_info.get('data_source', 'N/A')}")
            
        else:
            print("❌ FAILED!")
            print(f"Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ REQUEST FAILED: {e}")
        print("Make sure the backend server is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    test_prediction_api()