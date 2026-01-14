"""
Stock data fetching service using yfinance
Handles data retrieval, validation, and basic preprocessing for Indian stocks
Includes fallback mock data for demonstration when Yahoo Finance is unavailable
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class StockDataFetcher:
    """
    Service class for fetching and preprocessing stock data from Yahoo Finance
    Specialized for Indian stock market (NSE/BSE)
    Includes fallback mock data generation for demonstration purposes
    """
    
    # Common Indian stock suffixes
    INDIAN_SUFFIXES = ['.NS', '.BO']  # NSE and BSE
    
    def __init__(self):
        self.cache = {}  # Simple in-memory cache
        self.use_mock_data = False  # Flag to enable mock data
        
    def fetch_stock_data(
        self, 
        ticker: str, 
        start_date: datetime, 
        end_date: datetime,
        validate_indian: bool = True
    ) -> Optional[pd.DataFrame]:
        """
        Fetch stock data for given ticker and date range
        Falls back to mock data if Yahoo Finance is unavailable
        
        Args:
            ticker: Stock symbol (e.g., 'RELIANCE.NS')
            start_date: Start date for data
            end_date: End date for data
            validate_indian: Whether to validate Indian stock format
            
        Returns:
            DataFrame with OHLCV data or None if failed
        """
        try:
            # Validate Indian stock format
            if validate_indian and not self._is_indian_stock(ticker):
                logger.warning(f"Ticker {ticker} may not be an Indian stock")
                
            # Create cache key
            cache_key = f"{ticker}_{start_date.date()}_{end_date.date()}"
            
            # Check cache first
            if cache_key in self.cache:
                logger.info(f"Returning cached data for {ticker}")
                return self.cache[cache_key].copy()
            
            # Try to fetch data from yfinance first
            logger.info(f"Attempting to fetch data for {ticker} from Yahoo Finance")
            data = self._fetch_from_yfinance(ticker, start_date, end_date)
            
            # If yfinance fails, use mock data
            if data is None or data.empty:
                logger.warning(f"Yahoo Finance failed for {ticker}, using mock data")
                data = self._generate_mock_data(ticker, start_date, end_date)
                self.use_mock_data = True
            
            if data is None or data.empty:
                logger.error(f"No data available for ticker {ticker}")
                return None
                
            # Clean and validate data
            data = self._clean_data(data)
            
            # Cache the result
            self.cache[cache_key] = data.copy()
            
            logger.info(f"Successfully fetched {len(data)} data points for {ticker}")
            return data
            
        except Exception as e:
            logger.error(f"Error fetching data for {ticker}: {str(e)}")
            # Try mock data as last resort
            try:
                logger.info(f"Attempting mock data generation for {ticker}")
                data = self._generate_mock_data(ticker, start_date, end_date)
                if data is not None and not data.empty:
                    self.use_mock_data = True
                    return self._clean_data(data)
            except Exception as mock_error:
                logger.error(f"Mock data generation failed: {str(mock_error)}")
            
            return None
    
    def _fetch_from_yfinance(self, ticker: str, start_date: datetime, end_date: datetime) -> Optional[pd.DataFrame]:
        """
        Attempt to fetch data from Yahoo Finance
        """
        try:
            stock = yf.Ticker(ticker)
            
            # Download historical data
            data = stock.history(
                start=start_date,
                end=end_date,
                interval="1d",
                auto_adjust=True,
                prepost=False
            )
            
            if data.empty:
                logger.warning(f"No data returned from Yahoo Finance for {ticker}")
                return None
                
            return data
            
        except Exception as e:
            logger.error(f"Yahoo Finance error for {ticker}: {str(e)}")
            return None
    
    def _generate_mock_data(self, ticker: str, start_date: datetime, end_date: datetime) -> Optional[pd.DataFrame]:
        """
        Generate realistic mock stock data for demonstration purposes
        """
        try:
            logger.info(f"Generating mock data for {ticker}")
            
            # Generate date range
            dates = pd.date_range(start=start_date, end=end_date, freq='D')
            # Filter out weekends (assuming stock market is closed on weekends)
            dates = dates[dates.weekday < 5]  # Monday=0, Sunday=6
            
            if len(dates) == 0:
                return None
            
            # Base price based on ticker (different stocks have different price ranges)
            base_prices = {
                'RELIANCE.NS': 2500,
                'TCS.NS': 3500,
                'HDFCBANK.NS': 1600,
                'INFY.NS': 1400,
                'HINDUNILVR.NS': 2400,
                'ICICIBANK.NS': 900,
                'KOTAKBANK.NS': 1800,
                'BHARTIARTL.NS': 800,
                'ITC.NS': 450,
                'SBIN.NS': 600
            }
            
            base_price = base_prices.get(ticker, 1000)  # Default base price
            
            # Generate realistic price movements
            np.random.seed(hash(ticker) % 2**32)  # Consistent seed based on ticker
            
            # Generate returns with some trend and volatility
            n_days = len(dates)
            daily_returns = np.random.normal(0.0005, 0.02, n_days)  # Small positive drift, 2% daily volatility
            
            # Add some trend and mean reversion
            trend = np.linspace(-0.001, 0.001, n_days)  # Slight upward trend over time
            daily_returns += trend
            
            # Calculate cumulative prices
            price_multipliers = np.cumprod(1 + daily_returns)
            close_prices = base_price * price_multipliers
            
            # Generate OHLC data
            data = []
            for i, date in enumerate(dates):
                close = close_prices[i]
                
                # Generate intraday volatility
                daily_vol = abs(np.random.normal(0, 0.01))  # 1% intraday volatility
                
                # Open price (based on previous close with some gap)
                if i == 0:
                    open_price = close * (1 + np.random.normal(0, 0.005))
                else:
                    open_price = close_prices[i-1] * (1 + np.random.normal(0, 0.005))
                
                # High and Low
                high = max(open_price, close) * (1 + daily_vol)
                low = min(open_price, close) * (1 - daily_vol)
                
                # Volume (realistic range for Indian stocks)
                volume = int(np.random.lognormal(15, 0.5))  # Log-normal distribution for volume
                
                data.append({
                    'Open': round(open_price, 2),
                    'High': round(high, 2),
                    'Low': round(low, 2),
                    'Close': round(close, 2),
                    'Volume': volume
                })
            
            # Create DataFrame
            df = pd.DataFrame(data, index=dates)
            
            # Ensure High >= Low and other validations
            df['High'] = df[['High', 'Low', 'Open', 'Close']].max(axis=1)
            df['Low'] = df[['Low', 'Open', 'Close']].min(axis=1)
            
            logger.info(f"Generated {len(df)} mock data points for {ticker}")
            return df
            
        except Exception as e:
            logger.error(f"Error generating mock data for {ticker}: {str(e)}")
            return None
    
    def get_stock_info(self, ticker: str) -> Dict[str, Any]:
        """
        Get basic stock information and metadata
        Falls back to mock info if Yahoo Finance is unavailable
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Check if we got valid info
            if info and 'longName' in info:
                return {
                    'symbol': ticker,
                    'company_name': info.get('longName', 'Unknown'),
                    'sector': info.get('sector', 'Unknown'),
                    'industry': info.get('industry', 'Unknown'),
                    'market_cap': info.get('marketCap', 0),
                    'currency': info.get('currency', 'INR'),
                    'exchange': info.get('exchange', 'Unknown'),
                    'country': info.get('country', 'India')
                }
            else:
                # Fallback to mock info
                return self._get_mock_stock_info(ticker)
                
        except Exception as e:
            logger.error(f"Error fetching info for {ticker}: {str(e)}")
            return self._get_mock_stock_info(ticker)
    
    def _get_mock_stock_info(self, ticker: str) -> Dict[str, Any]:
        """Generate mock stock info for demonstration"""
        mock_info = {
            'RELIANCE.NS': {
                'company_name': 'Reliance Industries Limited',
                'sector': 'Energy',
                'industry': 'Oil & Gas Refining & Marketing'
            },
            'TCS.NS': {
                'company_name': 'Tata Consultancy Services Limited',
                'sector': 'Technology',
                'industry': 'Information Technology Services'
            },
            'HDFCBANK.NS': {
                'company_name': 'HDFC Bank Limited',
                'sector': 'Financial Services',
                'industry': 'Banks—Private Sector'
            },
            'INFY.NS': {
                'company_name': 'Infosys Limited',
                'sector': 'Technology',
                'industry': 'Information Technology Services'
            }
        }
        
        info = mock_info.get(ticker, {
            'company_name': f'Mock Company for {ticker}',
            'sector': 'Unknown',
            'industry': 'Unknown'
        })
        
        return {
            'symbol': ticker,
            'company_name': info['company_name'],
            'sector': info['sector'],
            'industry': info['industry'],
            'market_cap': 1000000000,  # Mock market cap
            'currency': 'INR',
            'exchange': 'NSE' if ticker.endswith('.NS') else 'BSE',
            'country': 'India',
            'data_source': 'mock'  # Indicate this is mock data
        }
    
    def _is_indian_stock(self, ticker: str) -> bool:
        """Check if ticker appears to be an Indian stock"""
        return any(ticker.endswith(suffix) for suffix in self.INDIAN_SUFFIXES)
    
    def _clean_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and validate stock data
        
        Args:
            data: Raw stock data from yfinance or mock generator
            
        Returns:
            Cleaned DataFrame
        """
        # Remove any rows with all NaN values
        data = data.dropna(how='all')
        
        # Ensure we have the required columns
        required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        missing_columns = [col for col in required_columns if col not in data.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        # Handle missing values
        # Forward fill first, then backward fill
        data[required_columns] = data[required_columns].ffill().bfill()
        
        # Validate price data (no negative prices)
        price_columns = ['Open', 'High', 'Low', 'Close']
        for col in price_columns:
            data[col] = data[col].clip(lower=0)
        
        # Validate volume (no negative volume)
        data['Volume'] = data['Volume'].clip(lower=0)
        
        # Ensure High >= Low, High >= Open, High >= Close
        data['High'] = data[['High', 'Low', 'Open', 'Close']].max(axis=1)
        data['Low'] = data[['Low', 'Open', 'Close']].min(axis=1)
        
        # Sort by date
        data = data.sort_index()
        
        return data
    
    def get_latest_price(self, ticker: str) -> Optional[float]:
        """
        Get the latest available price for a stock
        
        Args:
            ticker: Stock symbol
            
        Returns:
            Latest close price or None
        """
        try:
            # Fetch last 5 days of data to ensure we get the latest
            end_date = datetime.now()
            start_date = end_date - timedelta(days=5)
            
            data = self.fetch_stock_data(ticker, start_date, end_date)
            
            if data is not None and not data.empty:
                return float(data['Close'].iloc[-1])
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting latest price for {ticker}: {str(e)}")
            return None
    
    def validate_ticker_exists(self, ticker: str) -> bool:
        """
        Validate if a ticker exists and has data
        
        Args:
            ticker: Stock symbol to validate
            
        Returns:
            True if ticker exists and has data (including mock data)
        """
        try:
            # Try to fetch last 5 days of data
            end_date = datetime.now()
            start_date = end_date - timedelta(days=5)
            
            data = self.fetch_stock_data(ticker, start_date, end_date, validate_indian=False)
            
            return data is not None and not data.empty
            
        except Exception:
            return False
    
    def get_popular_indian_stocks(self) -> list:
        """
        Return a list of popular Indian stock tickers for demo purposes
        """
        return [
            'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'HINDUNILVR.NS',
            'ICICIBANK.NS', 'KOTAKBANK.NS', 'BHARTIARTL.NS', 'ITC.NS', 'SBIN.NS',
            'ASIANPAINT.NS', 'MARUTI.NS', 'AXISBANK.NS', 'LT.NS', 'NESTLEIND.NS',
            'WIPRO.NS', 'ULTRACEMCO.NS', 'TITAN.NS', 'HCLTECH.NS', 'BAJFINANCE.NS'
        ]
    
    def is_using_mock_data(self) -> bool:
        """
        Check if the service is currently using mock data
        """
        return self.use_mock_data