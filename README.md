# Intelligent Stock Market Anomaly Detection & Investment Insight System

## Project Overview
A comprehensive AI-powered system for stock market analysis combining:
- Real-time anomaly detection using hybrid ML approaches
- Technical analysis with user-selectable indicators
- LSTM-based price prediction with configurable horizons
- LLM-powered investment insights using Gemini API

## Architecture
- **Backend**: Python FastAPI with modular design
- **Frontend**: React with interactive dashboards
- **Data Source**: Yahoo Finance (Indian stocks - NSE/BSE)
- **ML Models**: LSTM Autoencoder, Isolation Forest, Statistical Methods
- **LLM Integration**: Google Gemini API for natural language insights

## Features
- Dynamic stock data fetching and preprocessing
- Hybrid anomaly detection with categorization
- User-selectable prediction horizons (1-30 days)
- Risk analysis and portfolio metrics
- Interactive visualizations with anomaly highlighting
- Natural language explanations of market behavior

## Academic Value
- Novel hybrid anomaly detection framework
- Comparative analysis of classical vs deep learning methods
- Explainable AI for financial decision making
- Research-ready implementation with clear documentation

## Setup Instructions
1. Install backend dependencies: `pip install -r backend/requirements.txt`
2. Install frontend dependencies: `cd frontend && npm install`
3. Configure Gemini API key in environment variables
4. Run backend: `uvicorn main:app --reload`
5. Run frontend: `npm start`

## Research Applications
- Suitable for final year project evaluation
- Research paper material on hybrid anomaly detection
- Viva defense with clear technical explanations
- Demo-ready with interactive visualizations