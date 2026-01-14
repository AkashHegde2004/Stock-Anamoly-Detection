"""
Data validation utilities for stock market data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, Tuple, List
import logging

logger = logging.getLogger(__name__)

def validate_stock_data(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """
    Validate stock data DataFrame for completeness and consistency
    
    Args:
        df: DataFrame with stock data
        
    Returns:
        Tuple of (is_valid, list_of_issues)
    """
    issues = []
    
    try:
        # Check required columns
        required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            issues.append(f"Missing required columns: {missing_columns}")
        
        # Check for empty DataFrame
        if df.empty:
            issues.append("DataFrame is empty")
            return False, issues
        
        # Check for negative prices
        price_columns = ['Open', 'High', 'Low', 'Close']
        for col in price_columns:
            if col in df.columns:
                negative_prices = (df[col] < 0).sum()
                if negative_prices > 0:
                    issues.append(f"Found {negative_prices} negative values in {col}")
        
        # Check for negative volume
        if 'Volume' in df.columns:
            negative_volume = (df['Volume'] < 0).sum()
            if negative_volume > 0:
                issues.append(f"Found {negative_volume} negative volume values")
        
        # Check High >= Low constraint
        if all(col in df.columns for col in ['High', 'Low']):
            invalid_high_low = (df['High'] < df['Low']).sum()
            if invalid_high_low > 0:
                issues.append(f"Found {invalid_high_low} rows where High < Low")
        
        # Check for excessive missing values
        for col in required_columns:
            if col in df.columns:
                missing_pct = df[col].isna().sum() / len(df) * 100
                if missing_pct > 10:  # More than 10% missing
                    issues.append(f"Column {col} has {missing_pct:.1f}% missing values")
        
        # Check for duplicate dates
        if df.index.duplicated().sum() > 0:
            issues.append(f"Found {df.index.duplicated().sum()} duplicate dates")
        
        # Check for reasonable price ranges (basic sanity check)
        if 'Close' in df.columns:
            close_prices = df['Close'].dropna()
            if len(close_prices) > 0:
                min_price = close_prices.min()
                max_price = close_prices.max()
                
                if min_price <= 0:
                    issues.append("Found zero or negative closing prices")
                
                if max_price / min_price > 1000:  # Price range too wide
                    issues.append(f"Suspicious price range: {min_price:.2f} to {max_price:.2f}")
        
        # Check for data continuity (gaps)
        if len(df) > 1:
            date_diffs = pd.Series(df.index).diff().dropna()
            max_gap = date_diffs.max().days
            
            if max_gap > 10:  # More than 10 days gap
                issues.append(f"Found data gap of {max_gap} days")
        
        is_valid = len(issues) == 0
        
        if is_valid:
            logger.info("Stock data validation passed")
        else:
            logger.warning(f"Stock data validation found {len(issues)} issues")
        
        return is_valid, issues
        
    except Exception as e:
        logger.error(f"Error during data validation: {str(e)}")
        return False, [f"Validation error: {str(e)}"]

def validate_date_range(
    start_date: datetime, 
    end_date: datetime,
    max_range_days: int = 3650  # ~10 years
) -> Tuple[bool, Optional[str]]:
    """
    Validate date range for data fetching
    
    Args:
        start_date: Start date
        end_date: End date
        max_range_days: Maximum allowed range in days
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Check if end_date is after start_date
        if end_date <= start_date:
            return False, "End date must be after start date"
        
        # Check if dates are not in the future
        today = datetime.now().date()
        if start_date.date() > today:
            return False, "Start date cannot be in the future"
        
        if end_date.date() > today:
            return False, "End date cannot be in the future"
        
        # Check range is not too large
        range_days = (end_date - start_date).days
        if range_days > max_range_days:
            return False, f"Date range too large: {range_days} days (max: {max_range_days})"
        
        # Check minimum range
        if range_days < 1:
            return False, "Date range must be at least 1 day"
        
        # Check if start date is not too old (optional)
        min_date = datetime(2000, 1, 1)  # Reasonable minimum for stock data
        if start_date < min_date:
            return False, f"Start date too old (minimum: {min_date.date()})"
        
        return True, None
        
    except Exception as e:
        logger.error(f"Error validating date range: {str(e)}")
        return False, f"Date validation error: {str(e)}"

def validate_ticker_format(ticker: str) -> Tuple[bool, Optional[str]]:
    """
    Validate ticker symbol format
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        if not ticker or not isinstance(ticker, str):
            return False, "Ticker must be a non-empty string"
        
        ticker = ticker.strip().upper()
        
        # Check length
        if len(ticker) < 2:
            return False, "Ticker must be at least 2 characters long"
        
        if len(ticker) > 20:
            return False, "Ticker too long (max 20 characters)"
        
        # Check for Indian stock suffixes
        indian_suffixes = ['.NS', '.BO']
        has_indian_suffix = any(ticker.endswith(suffix) for suffix in indian_suffixes)
        
        if not has_indian_suffix:
            return False, "Ticker should end with .NS (NSE) or .BO (BSE) for Indian stocks"
        
        # Check for valid characters (letters, numbers, dots, hyphens)
        import re
        if not re.match(r'^[A-Z0-9.-]+$', ticker):
            return False, "Ticker contains invalid characters"
        
        return True, None
        
    except Exception as e:
        logger.error(f"Error validating ticker: {str(e)}")
        return False, f"Ticker validation error: {str(e)}"

def validate_technical_indicators(indicators: List[str]) -> Tuple[bool, List[str]]:
    """
    Validate list of technical indicators
    
    Args:
        indicators: List of indicator names
        
    Returns:
        Tuple of (is_valid, list_of_invalid_indicators)
    """
    valid_indicators = {
        'sma_20', 'sma_50', 'sma_200',
        'ema_12', 'ema_26',
        'rsi', 'macd', 'bollinger_bands',
        'vwap', 'stochastic'
    }
    
    invalid_indicators = [ind for ind in indicators if ind not in valid_indicators]
    
    return len(invalid_indicators) == 0, invalid_indicators

def clean_stock_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and preprocess stock data
    
    Args:
        df: Raw stock data DataFrame
        
    Returns:
        Cleaned DataFrame
    """
    try:
        cleaned_df = df.copy()
        
        # Remove rows with all NaN values
        cleaned_df = cleaned_df.dropna(how='all')
        
        # Forward fill missing values, then backward fill
        cleaned_df = cleaned_df.fillna(method='ffill').fillna(method='bfill')
        
        # Ensure positive prices
        price_columns = ['Open', 'High', 'Low', 'Close']
        for col in price_columns:
            if col in cleaned_df.columns:
                cleaned_df[col] = cleaned_df[col].clip(lower=0.01)  # Minimum price of 0.01
        
        # Ensure non-negative volume
        if 'Volume' in cleaned_df.columns:
            cleaned_df['Volume'] = cleaned_df['Volume'].clip(lower=0)
        
        # Fix High/Low constraints
        if all(col in cleaned_df.columns for col in ['High', 'Low', 'Open', 'Close']):
            # Ensure High is the maximum of all prices
            cleaned_df['High'] = cleaned_df[['High', 'Low', 'Open', 'Close']].max(axis=1)
            # Ensure Low is the minimum of all prices
            cleaned_df['Low'] = cleaned_df[['High', 'Low', 'Open', 'Close']].min(axis=1)
        
        # Remove duplicate dates (keep last)
        cleaned_df = cleaned_df[~cleaned_df.index.duplicated(keep='last')]
        
        # Sort by date
        cleaned_df = cleaned_df.sort_index()
        
        logger.info(f"Data cleaning completed. Shape: {cleaned_df.shape}")
        return cleaned_df
        
    except Exception as e:
        logger.error(f"Error cleaning stock data: {str(e)}")
        return df  # Return original data if cleaning fails