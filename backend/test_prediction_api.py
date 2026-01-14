#!/usr/bin/env python3
"""
Test script for Price Prediction API
"""

import requests
import json
from datetime import datetime, timedelta

def test_prediction_api():
    """Test the prediction API endpoint"""
    
    # API endpoint
    base_url = "http://localhost:8000"
    
    # Test data
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=365)  # 1 year of data
    
    test_request = {
        "ticker": "RELIANCE.NS",
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "horizon": 7,  # 1 week prediction
        "include_confidence_bands": True
    }
    
    print("Testing Price Prediction API...")
    print(f"Request: {json.dumps(test_request, indent=2)}")
    
    try:
        # Test prediction endpoint
        response = requests.post(
            f"{base_url}/api/predictions/predict",
            json=test_request,
            timeout=60
        )
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ SUCCESS!")
            print(f"Predictions generated: {len(data.get('predictions', []))}")
            print(f"Model metrics: {data.get('model_metrics', {})}")
            print(f"Last actual price: {data.get('last_actual_price', 'N/A')}")
            
            # Show first few predictions
            predictions = data.get('predictions', [])
            if predictions:
                print("\nFirst few predictions:")
                for i, pred in enumerate(predictions[:3]):
                    print(f"  {i+1}. {pred['date']}: ₹{pred['predicted_price']:.2f}")
        else:
            print("❌ FAILED!")
            print(f"Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ REQUEST FAILED: {e}")
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    test_prediction_api()