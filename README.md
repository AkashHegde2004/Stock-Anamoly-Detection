# Anomaly Detection in Stocks Using Deep Learning Models with Integrated Anomaly Classification and Explainable AI Techniques

## Project Overview
A comprehensive deep learning-based system for stock market anomaly detection that combines advanced machine learning models with explainable AI techniques to provide intelligent stock market analysis and investment insights.

## Key Features
- **Deep Learning Anomaly Detection**: LSTM Autoencoder for sophisticated pattern recognition
- **Hybrid ML Approach**: Integration of Isolation Forest and statistical methods
- **Anomaly Classification**: Categorized detection of different anomaly types
- **Explainable AI**: LLM-powered natural language explanations using Gemini API
- **Real-time Analysis**: Live stock data processing from Yahoo Finance (NSE/BSE)
- **Interactive Visualizations**: Comprehensive dashboards with anomaly highlighting

## Technical Architecture
- **Backend**: Python FastAPI with modular microservices design
- **Frontend**: React with responsive UI and interactive charts
- **Data Pipeline**: Real-time stock data fetching and preprocessing
- **ML Models**: 
  - LSTM Autoencoder for temporal anomaly detection
  - Isolation Forest for outlier detection
  - Statistical methods for baseline comparison
- **AI Integration**: Google Gemini API for explainable insights
- **Database**: Efficient data storage and retrieval system

## Core Modules

### 1. Anomaly Detection Engine
- **LSTM Autoencoder**: Deep learning model for temporal pattern analysis
- **Isolation Forest**: Ensemble method for outlier detection
- **Statistical Methods**: Traditional approaches for comparison
- **Hybrid Classification**: Integrated approach for robust detection

### 2. Explainable AI Component
- **Natural Language Generation**: LLM-powered explanations
- **Anomaly Interpretation**: Context-aware analysis of detected patterns
- **Investment Insights**: AI-generated recommendations and risk assessments
- **Confidence Scoring**: Reliability metrics for predictions

### 3. Technical Analysis Suite
- **Real-time Data Processing**: Live market data integration
- **Technical Indicators**: RSI, MACD, Bollinger Bands, Moving Averages
- **Price Prediction**: LSTM-based forecasting with configurable horizons
- **Risk Analysis**: Comprehensive portfolio risk metrics

### 4. Interactive Dashboard
- **Anomaly Visualization**: Real-time anomaly detection and display
- **Comparative Analysis**: Side-by-side model performance comparison
- **Explainable Results**: Natural language interpretation of findings
- **User-friendly Interface**: Intuitive design for both technical and non-technical users

## Research Contributions
- **Novel Hybrid Framework**: Integration of multiple anomaly detection approaches
- **Explainable AI in Finance**: Application of LLM for financial decision support
- **Comparative Model Analysis**: Systematic evaluation of different ML approaches
- **Real-world Application**: Practical implementation for Indian stock markets

## Academic Applications
- **Final Year Project**: Complete implementation suitable for academic evaluation
- **Research Publication**: Novel methodology for anomaly detection in financial markets
- **Technical Documentation**: Comprehensive analysis and implementation details
- **Demonstration Ready**: Interactive system for project presentations and viva defense

## Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 14+
- Google Gemini API key

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
# Configure environment variables
cp .env.example .env
# Add your Gemini API key to .env
uvicorn main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

### Environment Configuration
```bash
# Backend .env file
GEMINI_API_KEY=your_gemini_api_key_here
DATABASE_URL=sqlite:///./stock_analysis.db
```

## Usage Guide

### 1. Stock Analysis
- Select stock ticker (NSE/BSE format)
- Choose date range for analysis
- View technical indicators and market data

### 2. Anomaly Detection
- Configure detection parameters
- Run hybrid anomaly detection models
- View classified anomalies with explanations

### 3. Price Prediction
- Select prediction horizon (1-30 days)
- Generate LSTM-based forecasts
- Analyze prediction confidence intervals

### 4. Risk Analysis
- Calculate comprehensive risk metrics
- Generate AI-powered risk assessments
- View portfolio optimization suggestions

## Model Performance
- **LSTM Autoencoder**: High accuracy in temporal pattern detection
- **Isolation Forest**: Effective outlier identification
- **Hybrid Approach**: Improved precision through model ensemble
- **Explainable AI**: Enhanced interpretability and user trust

## Research Methodology
1. **Data Collection**: Real-time stock market data from Yahoo Finance
2. **Preprocessing**: Data cleaning, normalization, and feature engineering
3. **Model Training**: Individual and ensemble model development
4. **Evaluation**: Comprehensive performance analysis and comparison
5. **Integration**: Explainable AI component for result interpretation
6. **Validation**: Real-world testing with Indian stock market data

## Future Enhancements
- **Multi-market Support**: Extension to global stock exchanges
- **Advanced Models**: Integration of transformer-based architectures
- **Real-time Alerts**: Automated anomaly notification system
- **Portfolio Management**: Advanced optimization algorithms

## Technical Specifications
- **Programming Languages**: Python, JavaScript
- **Frameworks**: FastAPI, React, TensorFlow/Keras
- **APIs**: Yahoo Finance, Google Gemini
- **Visualization**: Chart.js, D3.js
- **Database**: SQLite/PostgreSQL support

## Project Structure
```
├── backend/
│   ├── api/                 # API endpoints
│   ├── models/              # ML model implementations
│   ├── services/            # Business logic services
│   ├── utils/               # Utility functions
│   └── main.py             # FastAPI application
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/          # Application pages
│   │   └── utils/          # Frontend utilities
│   └── public/             # Static assets
└── README.md
```

## Contributing
This project is designed for academic research and educational purposes. Contributions are welcome for:
- Model improvements and optimizations
- Additional anomaly detection techniques
- Enhanced visualization features
- Extended market coverage

## License
Academic use license - suitable for educational and research purposes.

## Contact
For academic inquiries, technical support, or collaboration opportunities, please refer to the project documentation or contact the development team.