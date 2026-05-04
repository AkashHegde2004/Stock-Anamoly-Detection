"""
Stock data fetching service using TwelveData API
Reliable data source for both Indian and international stocks
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import logging
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import random
import os
import yfinance as yf

logger = logging.getLogger(__name__)

class StockDataFetcher:
    """
    Stock data fetching service using TwelveData API
    Supports both Indian and international stocks with reliable data access
    """
    
    # Common Indian stock suffixes
    INDIAN_SUFFIXES = ['.NS', '.BO']  # NSE and BSE
    
    # TwelveData API configuration
    TWELVEDATA_BASE_URL = "https://api.twelvedata.com"
    
    def __init__(self):
        self.cache = {}  # Simple in-memory cache
        self.use_mock_data = False  # Flag to enable mock data
        self.max_retries = 3
        self.retry_delay = 1  # seconds
        
        # Get API keys from environment
        self.api_key = os.getenv('TWELVEDATA_API_KEY')
        self.alpha_vantage_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        self.finnhub_key = os.getenv('FINNHUB_API_KEY')
        
        self.session = self._create_robust_session()
        
    def _create_robust_session(self):
        """Create a robust requests session with retry strategy"""
        session = requests.Session()
        
        # Define retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        
        # Mount adapter with retry strategy
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        # Set headers for TwelveData API
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json'
        })
        
        return session
    
    def _normalize_ticker(self, ticker: str) -> str:
        """Normalize common company names or incorrect tickers to standard Yahoo Finance tickers."""
        mapping = {
            'hdfc': 'HDFCBANK.NS',
            'hdfc bank': 'HDFCBANK.NS',
            'hdfcbank': 'HDFCBANK.NS',
            'apple': 'AAPL',
            'appl': 'AAPL',
            'googl': 'GOOGL',
            'google': 'GOOGL',
            'goog': 'GOOG',
            'reliance': 'RELIANCE.NS',
            'tcs': 'TCS.NS',
            'infosys': 'INFY.NS',
            'infy': 'INFY.NS',
            'amazon': 'AMZN',
            'tesla': 'TSLA',
            'microsoft': 'MSFT',
            'msft': 'MSFT',
            'facebook': 'META',
            'meta': 'META',
            'netflix': 'NFLX'
        }
        clean_ticker = str(ticker).strip().lower()
        if clean_ticker in mapping:
            return mapping[clean_ticker]
        return str(ticker).strip().upper()
    
    def _convert_ticker_to_twelvedata(self, ticker: str) -> str:
        """
        Convert ticker format to TwelveData format
        Examples: 
        - RELIANCE.NS → RELIANCE (TwelveData handles Indian stocks without suffix)
        - AAPL → AAPL (international stocks remain the same)
        """
        if ticker.endswith('.NS') or ticker.endswith('.BO'):
            # Remove Indian exchange suffixes for TwelveData
            return ticker.split('.')[0]
        else:
            # International stocks use ticker as-is
            return ticker
        
    def fetch_stock_data(
        self, 
        ticker: str, 
        start_date: datetime, 
        end_date: datetime,
        validate_indian: bool = True,
        force_real_data: bool = True
    ) -> Optional[pd.DataFrame]:
        """
        Fetch stock data using TwelveData API
        
        Args:
            ticker: Stock symbol (e.g., 'RELIANCE.NS', 'AAPL')
            start_date: Start date for data
            end_date: End date for data
            validate_indian: Whether to validate Indian stock format
            force_real_data: If True, tries harder to get real data before falling back to mock
            
        Returns:
            DataFrame with OHLCV data or None if failed
        """
        try:
            # Create cache key
            cache_key = f"{ticker}_{start_date.date()}_{end_date.date()}"
            
            # Check cache first (but skip if force_real_data is True)
            if not force_real_data and cache_key in self.cache:
                logger.info(f"Returning cached data for {ticker}")
                return self.cache[cache_key].copy()
            
            data = None
            
            if force_real_data:
                logger.info(f"Fetching real data for {ticker} using yfinance")
                try:
                    # Ticker string handling for yfinance - keep standard for US, ensure `.NS` or `.BO` for India
                    ticker = self._normalize_ticker(ticker)
                    yf_ticker = ticker
                    yf_data = yf.download(yf_ticker, start=start_date.strftime('%Y-%m-%d'), end=end_date.strftime('%Y-%m-%d'), progress=False)
                    if isinstance(yf_data.columns, pd.MultiIndex):
                        yf_data.columns = yf_data.columns.droplevel(1)
                    if not yf_data.empty and 'Close' in yf_data.columns:
                        yf_data.index.name = 'Date'
                        # Standardize columns to expected format
                        data = yf_data[['Open', 'High', 'Low', 'Close', 'Volume']]
                except Exception as e:
                    logger.warning(f"yfinance fetch failed for {ticker}: {str(e)}")
            
            # Fallback to TwelveData if yfinance failed
            if (data is None or data.empty) and force_real_data:
                logger.info(f"Yfinance failed, fallback to TwelveData API for {ticker}")
                data = self._fetch_with_twelvedata(ticker, start_date, end_date)
            
            # If real data failed, use mock data as fallback
            if data is None or data.empty:
                if force_real_data:
                    logger.warning(f"All APIs failed for {ticker}, using mock data as fallback")
                else:
                    logger.info(f"Using mock data for {ticker}")
                data = self._generate_mock_data(ticker, start_date, end_date)
                self.use_mock_data = True
            else:
                self.use_mock_data = False
                logger.info(f"Successfully fetched REAL data for {ticker}")
            
            if data is None or data.empty:
                logger.error(f"No data available for ticker {ticker}")
                return None
                
            # Clean and validate data
            data = self._clean_data(data)
            
            # Cache the result
            self.cache[cache_key] = data.copy()
            
            logger.info(f"Successfully fetched {len(data)} data points for {ticker} (Real data: {not self.use_mock_data})")
            return data
            
        except Exception as e:
            logger.error(f"Error fetching data for {ticker}: {str(e)}")
            return None
    
    def _fetch_with_twelvedata(self, ticker: str, start_date: datetime, end_date: datetime) -> Optional[pd.DataFrame]:
        """
        Fetch data using TwelveData API
        """
        try:
            # Convert ticker to TwelveData format
            twelvedata_ticker = self._convert_ticker_to_twelvedata(ticker)
            
            # Calculate the number of days for outputsize
            days_diff = (end_date - start_date).days
            outputsize = min(max(days_diff + 10, 30), 5000)  # TwelveData limit
            
            # TwelveData time series endpoint
            url = f"{self.TWELVEDATA_BASE_URL}/time_series"
            params = {
                'symbol': twelvedata_ticker,
                'interval': '1day',
                'outputsize': outputsize,
                'apikey': self.api_key
            }
            
            logger.info(f"Fetching data for {twelvedata_ticker} from TwelveData API")
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Check for API errors
            if 'status' in data and data['status'] == 'error':
                logger.warning(f"TwelveData API error for {ticker}: {data.get('message', 'Unknown error')}")
                return None
            
            if 'values' not in data or not data['values']:
                logger.warning(f"No data returned from TwelveData for {ticker}")
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(data['values'])
            
            # Clean and format data
            df = self._convert_twelvedata_to_dataframe(df)
            
            if df.empty:
                logger.warning(f"Empty DataFrame after conversion for {ticker}")
                return None
            
            # Filter data to requested date range
            df = df[(df.index >= start_date) & (df.index <= end_date)]
            
            if df.empty:
                logger.warning(f"No data in requested date range for {ticker}")
                return None
            
            logger.info(f"Successfully fetched {len(df)} data points for {ticker} from TwelveData")
            return df
            
        except requests.exceptions.RequestException as e:
            logger.warning(f"TwelveData request failed for {ticker}: {str(e)}")
            return None
        except Exception as e:
            logger.warning(f"TwelveData fetch failed for {ticker}: {str(e)}")
            return None
    
    def _convert_twelvedata_to_dataframe(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Convert TwelveData response to pandas DataFrame matching expected format
        """
        try:
            # Rename columns to match expected format
            column_mapping = {
                'datetime': 'Date',
                'open': 'Open',
                'high': 'High', 
                'low': 'Low',
                'close': 'Close',
                'volume': 'Volume'
            }
            
            df = data.rename(columns=column_mapping)
            
            # Convert Date column to datetime and set as index
            df['Date'] = pd.to_datetime(df['Date'])
            df.set_index('Date', inplace=True)
            
            # Convert price columns to float
            price_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
            for col in price_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Sort by date (ascending)
            df = df.sort_index()
            
            # Remove any rows with NaN values
            df = df.dropna()
            
            return df
            
        except Exception as e:
            logger.error(f"Error converting TwelveData response: {str(e)}")
            return pd.DataFrame()
    
    def get_popular_indian_stocks(self) -> list:
        return ['RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS', 'SBIN.NS']

    def validate_ticker_exists(self, ticker: str) -> bool:
        return True

    def is_using_mock_data(self) -> bool:
        return self.use_mock_data

    @staticmethod
    def _hist_last_close(hist: pd.DataFrame) -> Optional[float]:
        """Return last adjusted close as float, handling odd yfinance column shapes."""
        if hist is None or hist.empty or 'Close' not in hist.columns:
            return None
        close = hist['Close']
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        try:
            val = float(close.iloc[-1])
            if not np.isfinite(val) or val <= 0:
                return None
            return val
        except (TypeError, ValueError, IndexError):
            return None

    @staticmethod
    def _hist_prior_close(hist: pd.DataFrame) -> Optional[float]:
        """Previous trading day's close from history (second-to-last row)."""
        if hist is None or hist.empty or 'Close' not in hist.columns:
            return None
        close = hist['Close']
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        if len(close) < 2:
            return None
        try:
            val = float(close.iloc[-2])
            if not np.isfinite(val) or val <= 0:
                return None
            return val
        except (TypeError, ValueError, IndexError):
            return None

    @staticmethod
    def _yf_fast_quote(yf_ticker) -> tuple:
        """
        Prefer Yahoo fast_info (same underlying feed as Google Finance / Yahoo quotes):
        lastPrice ≈ latest trade; regularMarketPreviousClose for session change baseline.
        Returns (last_price or None, previous_close or None).
        """
        try:
            fi = yf_ticker.fast_info
            if not fi:
                return None, None
            last = fi.get("lastPrice")
            prev = fi.get("regularMarketPreviousClose") or fi.get("previousClose")
            out_last = None
            out_prev = None
            if last is not None:
                try:
                    v = float(last)
                    if np.isfinite(v) and v > 0:
                        out_last = v
                except (TypeError, ValueError):
                    pass
            if prev is not None:
                try:
                    v = float(prev)
                    if np.isfinite(v) and v > 0:
                        out_prev = v
                except (TypeError, ValueError):
                    pass
            return out_last, out_prev
        except Exception:
            return None, None

    def get_stock_info(self, ticker: str) -> Dict[str, Any]:
        """
        Get basic stock information using yfinance, Finnhub, and TwelveData APIs
        """
        try:
            ticker = self._normalize_ticker(ticker)
            # 1. Try yfinance for highly accurate and live info
            logger.info(f"Fetching stock info for {ticker} using yfinance")
            yf_ticker = yf.Ticker(ticker)
            fast_last, fast_prev = self._yf_fast_quote(yf_ticker)
            # Longer window so we always have a prior session; auto_adjust for split-safe closes
            hist = yf_ticker.history(period="10d", auto_adjust=True, actions=False)
            hist_last = self._hist_last_close(hist)

            # Prefer fast_info lastPrice (live / last trade); fall back to daily history
            current_price = fast_last or hist_last
            if current_price is not None:
                full_info = {}
                try:
                    full_info = yf_ticker.info or {}
                except Exception:
                    pass

                previous_close = fast_prev
                if previous_close is None:
                    pc = full_info.get('previousClose') or full_info.get('regularMarketPreviousClose')
                    if pc is not None:
                        try:
                            pc = float(pc)
                            if np.isfinite(pc) and pc > 0:
                                previous_close = pc
                        except (TypeError, ValueError):
                            pass
                if previous_close is None:
                    previous_close = self._hist_prior_close(hist) or current_price

                change = current_price - previous_close
                pct_change = (change / previous_close * 100) if previous_close and previous_close != 0 else 0.0

                name = full_info.get('longName', full_info.get('shortName', ticker)) if full_info else ticker
                currency = full_info.get('currency') or ('INR' if ticker.endswith('.NS') or ticker.endswith('.BO') else 'USD')
                exchange = full_info.get('exchange') or ('NSE' if ticker.endswith('.NS') else ('BSE' if ticker.endswith('.BO') else 'Unknown'))
                if not name:
                    name = ticker

                return {
                    'symbol': ticker,
                    'name': name,
                    'exchange': exchange,
                    'currency': currency,
                    'current_price': round(float(current_price), 2),
                    'previous_close': round(float(previous_close), 2),
                    'change': round(float(change), 4),
                    'percent_change': round(float(pct_change), 4),
                    'quote_source': 'yfinance_fast_info' if fast_last else 'yfinance_history',
                }
        except Exception as e:
            logger.warning(f"yfinance failed to fetch stock info for {ticker}: {str(e)}")

        try:
            # 2. Try Finnhub fallback if valid API key exists
            if self.finnhub_key and not self._is_indian_stock(ticker):
                url = "https://finnhub.io/api/v1/quote"
                params = {'symbol': ticker, 'token': self.finnhub_key}
                response = self.session.get(url, params=params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    if 'c' in data and data['c'] > 0:
                        return {
                            'symbol': ticker,
                            'name': ticker,
                            'exchange': 'US',
                            'currency': 'USD',
                            'current_price': float(data['c']),
                            'previous_close': float(data['pc']),
                            'change': float(data['d']),
                            'percent_change': float(data['dp'])
                        }
        except Exception as e:
            logger.warning(f"Finnhub quote API error for {ticker}: {str(e)}")

        try:
            # 3. TwelveData final fallback
            twelvedata_ticker = self._convert_ticker_to_twelvedata(ticker)
            url = f"{self.TWELVEDATA_BASE_URL}/quote"
            params = {
                'symbol': twelvedata_ticker,
                'apikey': self.api_key
            }
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if 'status' in data and data['status'] == 'error':
                return self._get_mock_stock_info(ticker)
            
            return {
                'symbol': ticker,
                'name': data.get('name', ticker),
                'exchange': data.get('exchange', 'Unknown'),
                'currency': data.get('currency', 'USD'),
                'current_price': float(data.get('close', 0)),
                'previous_close': float(data.get('previous_close', 0)),
                'change': float(data.get('change', 0)),
                'percent_change': float(data.get('percent_change', 0))
            }
            
        except Exception as e:
            logger.warning(f"Failed to fetch stock info for {ticker} using all APIs: {str(e)}")
            return self._get_mock_stock_info(ticker)
    
    def get_latest_price(self, ticker: str) -> float:
        """
        Get the latest stock price using TwelveData API
        """
        try:
            ticker = self._normalize_ticker(ticker)
            info = self.get_stock_info(ticker)
            return info.get('current_price', 0.0)
        except Exception as e:
            logger.warning(f"Failed to fetch latest price for {ticker}: {str(e)}")
            return 0.0
    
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
            
            # Base price based on ticker (realistic current prices as of 2024)
            base_prices = {
                'RELIANCE.NS': 3000,      # Reliance Industries
                'TCS.NS': 3750,           # Tata Consultancy Services
                'HDFCBANK.NS': 1600,      # HDFC Bank
                'INFY.NS': 1500,          # Infosys
                'HINDUNILVR.NS': 2600,    # Hindustan Unilever
                'AAPL': 180,              # Apple
                'GOOGL': 140,             # Google
                'MSFT': 350,              # Microsoft
            }
            
            base_price = base_prices.get(ticker, 1000)  # Default base price
            
            # Generate realistic price movements
            np.random.seed(hash(ticker) % 2**32)  # Consistent seed based on ticker
            
            # Generate returns with some trend and volatility
            n_days = len(dates)
            daily_returns = np.random.normal(0.0002, 0.015, n_days)
            
            # Calculate cumulative prices
            price_multipliers = np.cumprod(1 + daily_returns)
            close_prices = base_price * price_multipliers
            
            # Generate OHLC data
            data = []
            for i, date in enumerate(dates):
                close = close_prices[i]
                
                # Generate intraday volatility
                daily_vol = abs(np.random.normal(0, 0.01))
                
                # Open price
                if i == 0:
                    open_price = close * (1 + np.random.normal(0, 0.005))
                else:
                    open_price = close_prices[i-1] * (1 + np.random.normal(0, 0.005))
                
                # High and Low
                high = max(open_price, close) * (1 + daily_vol)
                low = min(open_price, close) * (1 - daily_vol)
                
                # Volume
                volume = int(np.random.lognormal(15, 0.5))
                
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
    
    def _get_mock_stock_info(self, ticker: str) -> Dict[str, Any]:
        """Generate realistic mock stock info for demonstration"""
        mock_data = {
            'RELIANCE.NS': {'name': 'Reliance Industries Limited', 'exchange': 'NSE', 'currency': 'INR', 'price': 3163.0, 'prev': 3120.0},
            'TCS.NS': {'name': 'Tata Consultancy Services Limited', 'exchange': 'NSE', 'currency': 'INR', 'price': 3850.0, 'prev': 3800.0},
            'HDFCBANK.NS': {'name': 'HDFC Bank Limited', 'exchange': 'NSE', 'currency': 'INR', 'price': 1650.0, 'prev': 1620.0},
            'INFY.NS': {'name': 'Infosys Limited', 'exchange': 'NSE', 'currency': 'INR', 'price': 1520.0, 'prev': 1500.0},
            'AAPL': {'name': 'Apple Inc.', 'exchange': 'NASDAQ', 'currency': 'USD', 'price': 185.0, 'prev': 182.0},
            'GOOGL': {'name': 'Alphabet Inc.', 'exchange': 'NASDAQ', 'currency': 'USD', 'price': 145.0, 'prev': 142.0},
            'MSFT': {'name': 'Microsoft Corporation', 'exchange': 'NASDAQ', 'currency': 'USD', 'price': 375.0, 'prev': 370.0}
        }
        
        info = mock_data.get(ticker, {
            'name': f'Mock Company for {ticker}',
            'exchange': 'NSE' if ticker.endswith('.NS') else 'Unknown',
            'currency': 'INR' if ticker.endswith('.NS') else 'USD',
            'price': 1000.0,
            'prev': 980.0
        })
        
        price = info['price']
        prev = info['prev']
        change = price - prev
        pct_change = (change / prev * 100) if prev != 0 else 0
        
        return {
            'symbol': ticker,
            'name': info['name'],
            'exchange': info['exchange'],
            'currency': info['currency'],
            'current_price': float(price),
            'previous_close': float(prev),
            'change': float(change),
            'percent_change': float(pct_change)
        }
    
    def _is_indian_stock(self, ticker: str) -> bool:
        """Check if ticker appears to be an Indian stock"""
        return any(ticker.endswith(suffix) for suffix in self.INDIAN_SUFFIXES)
    
    def _clean_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and validate stock data
        """
        # Remove any rows with all NaN values
        data = data.dropna(how='all')
        
        # Ensure we have the required columns
        required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        missing_columns = [col for col in required_columns if col not in data.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        # Handle missing values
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