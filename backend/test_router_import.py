#!/usr/bin/env python3
"""
Test router import
"""

try:
    print("Testing individual imports...")
    
    from fastapi import APIRouter, HTTPException, Query
    print("✅ FastAPI imports OK")
    
    from services.data_fetcher import StockDataFetcher
    print("✅ StockDataFetcher OK")
    
    from services.technical_indicators import TechnicalIndicatorService
    print("✅ TechnicalIndicatorService OK")
    
    from services.prediction_service import PredictionService
    print("✅ PredictionService OK")
    
    from services.risk_analysis import RiskAnalysisService
    print("✅ RiskAnalysisService OK")
    
    from schemas.stock_schemas import PredictionRequest, PredictionResponse, PredictionHorizon, RiskMetrics
    print("✅ Schema imports OK")
    
    print("\nTesting full module import...")
    import api.prediction_routes
    print("✅ Module imported")
    
    print("Module attributes:", [attr for attr in dir(api.prediction_routes) if not attr.startswith('_')])
    
    if hasattr(api.prediction_routes, 'router'):
        print("✅ Router found!")
    else:
        print("❌ Router not found!")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()