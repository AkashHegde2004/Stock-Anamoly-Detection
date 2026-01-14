#!/usr/bin/env python3

import requests
import json
from datetime import datetime, timedelta

def test_anomaly_detection():
    """Test the anomaly detection API endpoint"""
    
    base_url = "http://localhost:8000"
    
    # Test data
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    test_request = {
        "ticker": "RELIANCE.NS",
        "start_date": start_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "sensitivity": 0.05,
        "methods": ["lstm_autoencoder", "isolation_forest", "statistical"]
    }
    
    print("Testing Anomaly Detection API...")
    print(f"Request: {json.dumps(test_request, indent=2)}")
    
    try:
        # Make API request
        response = requests.post(
            f"{base_url}/api/anomalies/detect",
            json=test_request,
            timeout=60
        )
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ SUCCESS!")
            print(f"Total anomalies detected: {data['total_anomalies']}")
            print(f"Detection summary: {data['detection_summary']}")
            
            if data['anomalies']:
                print(f"\nFirst few anomalies:")
                for i, anomaly in enumerate(data['anomalies'][:3]):
                    print(f"  {i+1}. {anomaly['date']}: {anomaly['anomaly_type']} (severity: {anomaly['severity_score']:.3f})")
            
        else:
            print(f"❌ FAILED: {response.status_code}")
            print(f"Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ REQUEST FAILED: {e}")
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    test_anomaly_detection()