# Anomaly Detection in Stocks Using Deep Learning Models - Frontend

A React-based frontend for the "Anomaly Detection in Stocks Using Deep Learning Models with Integrated Anomaly Classification and Explainable AI Techniques" project that provides comprehensive stock analysis, deep learning-based anomaly detection, price prediction, and explainable AI insights for Indian stocks (NSE/BSE).

## Project Overview

This frontend application is part of an academic research project focused on developing advanced deep learning models for stock market anomaly detection. The system integrates multiple machine learning approaches with explainable AI techniques to provide intelligent stock market analysis.

## Key Features

- � ***Deep Learning Anomaly Detection** - LSTM Autoencoder for sophisticated pattern recognition
- 🔍 **Hybrid ML Approach** - Integration of Isolation Forest and statistical methods  
- 📊 **Anomaly Classification** - Categorized detection with explainable results
- 🤖 **Explainable AI** - LLM-powered natural language explanations
- 📈 **Technical Analysis** - Comprehensive technical indicators and market analysis
- 🔮 **Price Prediction** - LSTM-based forecasting with confidence intervals
- ⚠️ **Risk Analysis** - Advanced risk metrics and portfolio optimization

## Technical Architecture

- **React 18** - Modern React with functional components and hooks
- **Chart.js** - Interactive visualizations for anomaly detection and analysis
- **React Router** - Single-page application routing
- **Axios** - RESTful API communication with backend services
- **Responsive Design** - Mobile-first approach with CSS Grid and Flexbox

## Academic Research Focus

This frontend supports the following research objectives:
- **Anomaly Detection Visualization** - Interactive display of detected anomalies with classification
- **Model Comparison Interface** - Side-by-side comparison of different ML approaches
- **Explainable AI Dashboard** - Natural language interpretation of model results
- **Performance Analytics** - Comprehensive metrics and evaluation displays

## Getting Started

### Prerequisites

- Node.js (v16 or higher)
- npm or yarn
- Backend API running on `http://localhost:8000`

### Installation

1. Install dependencies:
```bash
npm install
```

2. Start the development server:
```bash
npm start
```

3. Open [http://localhost:3000](http://localhost:3000) in your browser

### Build for Production

```bash
npm run build
```

## Project Structure

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/
│   │   └── Navbar.js          # Navigation component
│   ├── pages/
│   │   ├── Dashboard.js       # Main dashboard
│   │   ├── StockAnalysis.js   # Stock data analysis
│   │   ├── AnomalyDetection.js # Anomaly detection
│   │   ├── PricePrediction.js # Price predictions
│   │   └── RiskAnalysis.js    # Risk analysis
│   ├── config/
│   │   └── api.js             # API configuration
│   ├── utils/
│   │   └── formatters.js      # Utility functions
│   ├── App.js                 # Main app component
│   ├── App.css                # Global styles
│   └── index.js               # Entry point
└── package.json
```

## Available Pages

### 1. Dashboard (`/`)
- System overview and status
- Popular Indian stocks
- Feature highlights
- Getting started guide

### 2. Stock Analysis (`/analysis`)
- Stock data fetching with date range selection
- Technical indicators (SMA, EMA, RSI, MACD, Bollinger Bands, etc.)
- Interactive price charts
- Stock statistics and metadata

### 3. Anomaly Detection (`/anomalies`)
- Hybrid anomaly detection methods
- Configurable sensitivity levels
- Anomaly categorization and visualization
- Supporting indicators and confidence scores

### 4. Price Prediction (`/predictions`)
- LSTM-based price predictions
- User-selectable prediction horizons (1, 7, 14, 30 days)
- Confidence bands and model performance metrics
- Prediction charts and detailed results

### 5. Risk Analysis (`/risk`)
- Comprehensive risk metrics (VaR, CVaR, Sharpe ratio, etc.)
- Volatility and drawdown analysis
- AI-powered risk insights and recommendations
- Interactive risk visualizations

## Configuration

### API Endpoints
The frontend communicates with the backend through REST APIs. Default configuration:
- Base URL: `http://localhost:8000`
- Proxy configured in `package.json` for development

### Supported Stocks
The system supports Indian stocks from NSE/BSE with `.NS` and `.BO` suffixes:
- RELIANCE.NS, TCS.NS, HDFCBANK.NS, INFY.NS, etc.

### Technical Indicators
- Simple Moving Averages (SMA 20, 50, 200)
- Exponential Moving Averages (EMA 12, 26)
- RSI, MACD, Bollinger Bands, VWAP, Stochastic Oscillator

## Usage Tips

1. **Stock Selection**: Use the datalist suggestions for popular Indian stocks
2. **Date Ranges**: Select appropriate historical data ranges for analysis
3. **Technical Indicators**: Choose relevant indicators based on your analysis needs
4. **Anomaly Sensitivity**: Adjust sensitivity based on desired detection granularity
5. **Prediction Horizons**: Shorter horizons generally provide better accuracy

## Responsive Design

The application is fully responsive and works on:
- Desktop computers
- Tablets
- Mobile devices

## Browser Support

- Chrome (recommended)
- Firefox
- Safari
- Edge

## Development

### Available Scripts

- `npm start` - Start development server
- `npm build` - Build for production
- `npm test` - Run tests
- `npm eject` - Eject from Create React App (not recommended)

### Code Style

- Functional components with hooks
- Consistent naming conventions
- Modular CSS with utility classes
- Error handling and loading states
- Accessibility considerations

## API Integration

The frontend expects the following backend endpoints:
- `POST /api/stocks/data` - Fetch stock data
- `POST /api/anomalies/detect` - Detect anomalies
- `POST /api/predictions/predict` - Generate predictions
- `POST /api/risk/analyze` - Analyze risk
- `POST /api/llm/risk-insights` - Get AI insights

## Contributing

1. Follow the existing code style
2. Add proper error handling
3. Include loading states for async operations
4. Test on multiple screen sizes
5. Update documentation as needed

## License

This project is part of the Intelligent Stock Market Analysis System for educational and research purposes.