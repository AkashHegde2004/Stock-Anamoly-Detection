"""
Technical Analysis Indicators Service
Implements various technical indicators for stock analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import ta
import logging

logger = logging.getLogger(__name__)

class TechnicalIndicatorService:
    """
    Service class for computing technical indicators
    Supports user-selectable indicators with dynamic computation
    """
    
    def __init__(self):
        self.available_indicators = {
            'sma_20': self._calculate_sma_20,
            'sma_50': self._calculate_sma_50,
            'sma_200': self._calculate_sma_200,
            'ema_12': self._calculate_ema_12,
            'ema_26': self._calculate_ema_26,
            'rsi': self._calculate_rsi,
            'macd': self._calculate_macd,
            'bollinger_bands': self._calculate_bollinger_bands,
            'vwap': self._calculate_vwap,
            'stochastic': self._calculate_stochastic
        }
    
    def calculate_indicators(
        self, 
        data: pd.DataFrame, 
        indicators: List[str]
    ) -> pd.DataFrame:
        """
        Calculate selected technical indicators for stock data
        
        Args:
            data: DataFrame with OHLCV data
            indicators: List of indicator names to calculate
            
        Returns:
            DataFrame with original data plus calculated indicators
        """
        try:
            # Create a copy to avoid modifying original data
            result_data = data.copy()
            
            # Calculate each requested indicator
            for indicator in indicators:
                if indicator in self.available_indicators:
                    logger.info(f"Calculating {indicator}")
                    indicator_data = self.available_indicators[indicator](data)
                    
                    # Merge indicator data with result
                    if isinstance(indicator_data, dict):
                        # Multiple columns (e.g., MACD, Bollinger Bands)
                        for col_name, values in indicator_data.items():
                            result_data[col_name] = values
                    else:
                        # Single column
                        result_data[indicator] = indicator_data
                else:
                    logger.warning(f"Unknown indicator: {indicator}")
            
            return result_data
            
        except Exception as e:
            logger.error(f"Error calculating indicators: {str(e)}")
            return data
    
    def get_latest_indicator_values(
        self, 
        data: pd.DataFrame, 
        indicators: List[str]
    ) -> Dict[str, float]:
        """
        Get the latest values of calculated indicators
        
        Args:
            data: DataFrame with calculated indicators
            indicators: List of indicator names
            
        Returns:
            Dictionary with latest indicator values
        """
        latest_values = {}
        
        try:
            for indicator in indicators:
                if indicator == 'macd':
                    # MACD has multiple components
                    latest_values['macd_line'] = float(data['macd_line'].iloc[-1]) if 'macd_line' in data else 0.0
                    latest_values['macd_signal'] = float(data['macd_signal'].iloc[-1]) if 'macd_signal' in data else 0.0
                    latest_values['macd_histogram'] = float(data['macd_histogram'].iloc[-1]) if 'macd_histogram' in data else 0.0
                elif indicator == 'bollinger_bands':
                    # Bollinger Bands have multiple components
                    latest_values['bb_upper'] = float(data['bb_upper'].iloc[-1]) if 'bb_upper' in data else 0.0
                    latest_values['bb_middle'] = float(data['bb_middle'].iloc[-1]) if 'bb_middle' in data else 0.0
                    latest_values['bb_lower'] = float(data['bb_lower'].iloc[-1]) if 'bb_lower' in data else 0.0
                elif indicator == 'stochastic':
                    # Stochastic has multiple components
                    latest_values['stoch_k'] = float(data['stoch_k'].iloc[-1]) if 'stoch_k' in data else 0.0
                    latest_values['stoch_d'] = float(data['stoch_d'].iloc[-1]) if 'stoch_d' in data else 0.0
                else:
                    # Single value indicators
                    if indicator in data.columns:
                        latest_values[indicator] = float(data[indicator].iloc[-1])
                    
        except Exception as e:
            logger.error(f"Error getting latest indicator values: {str(e)}")
        
        return latest_values
    
    # Individual indicator calculation methods
    
    def _calculate_sma_20(self, data: pd.DataFrame) -> pd.Series:
        """Calculate 20-period Simple Moving Average"""
        return ta.trend.sma_indicator(data['Close'], window=20)
    
    def _calculate_sma_50(self, data: pd.DataFrame) -> pd.Series:
        """Calculate 50-period Simple Moving Average"""
        return ta.trend.sma_indicator(data['Close'], window=50)
    
    def _calculate_sma_200(self, data: pd.DataFrame) -> pd.Series:
        """Calculate 200-period Simple Moving Average"""
        return ta.trend.sma_indicator(data['Close'], window=200)
    
    def _calculate_ema_12(self, data: pd.DataFrame) -> pd.Series:
        """Calculate 12-period Exponential Moving Average"""
        return ta.trend.ema_indicator(data['Close'], window=12)
    
    def _calculate_ema_26(self, data: pd.DataFrame) -> pd.Series:
        """Calculate 26-period Exponential Moving Average"""
        return ta.trend.ema_indicator(data['Close'], window=26)
    
    def _calculate_rsi(self, data: pd.DataFrame) -> pd.Series:
        """Calculate Relative Strength Index (14-period)"""
        return ta.momentum.rsi(data['Close'], window=14)
    
    def _calculate_macd(self, data: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        macd_line = ta.trend.macd(data['Close'])
        macd_signal = ta.trend.macd_signal(data['Close'])
        macd_histogram = ta.trend.macd_diff(data['Close'])
        
        return {
            'macd_line': macd_line,
            'macd_signal': macd_signal,
            'macd_histogram': macd_histogram
        }
    
    def _calculate_bollinger_bands(self, data: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate Bollinger Bands (20-period, 2 std dev)"""
        bb_upper = ta.volatility.bollinger_hband(data['Close'])
        bb_middle = ta.volatility.bollinger_mavg(data['Close'])
        bb_lower = ta.volatility.bollinger_lband(data['Close'])
        
        return {
            'bb_upper': bb_upper,
            'bb_middle': bb_middle,
            'bb_lower': bb_lower
        }
    
    def _calculate_vwap(self, data: pd.DataFrame) -> pd.Series:
        """Calculate Volume Weighted Average Price"""
        return ta.volume.volume_weighted_average_price(
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            volume=data['Volume']
        )
    
    def _calculate_stochastic(self, data: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate Stochastic Oscillator"""
        stoch_k = ta.momentum.stoch(
            high=data['High'],
            low=data['Low'],
            close=data['Close']
        )
        stoch_d = ta.momentum.stoch_signal(
            high=data['High'],
            low=data['Low'],
            close=data['Close']
        )
        
        return {
            'stoch_k': stoch_k,
            'stoch_d': stoch_d
        }
    
    def get_trend_analysis(self, data: pd.DataFrame) -> Dict[str, str]:
        """
        Analyze current trend based on multiple indicators
        
        Args:
            data: DataFrame with calculated indicators
            
        Returns:
            Dictionary with trend analysis
        """
        analysis = {}
        
        try:
            latest_close = data['Close'].iloc[-1]
            
            # SMA trend analysis
            if 'sma_20' in data.columns and 'sma_50' in data.columns:
                sma_20 = data['sma_20'].iloc[-1]
                sma_50 = data['sma_50'].iloc[-1]
                
                if latest_close > sma_20 > sma_50:
                    analysis['sma_trend'] = 'Strong Uptrend'
                elif latest_close > sma_20 and sma_20 < sma_50:
                    analysis['sma_trend'] = 'Weak Uptrend'
                elif latest_close < sma_20 < sma_50:
                    analysis['sma_trend'] = 'Strong Downtrend'
                else:
                    analysis['sma_trend'] = 'Weak Downtrend'
            
            # RSI analysis
            if 'rsi' in data.columns:
                rsi = data['rsi'].iloc[-1]
                if rsi > 70:
                    analysis['rsi_signal'] = 'Overbought'
                elif rsi < 30:
                    analysis['rsi_signal'] = 'Oversold'
                else:
                    analysis['rsi_signal'] = 'Neutral'
            
            # MACD analysis
            if 'macd_line' in data.columns and 'macd_signal' in data.columns:
                macd_line = data['macd_line'].iloc[-1]
                macd_signal = data['macd_signal'].iloc[-1]
                
                if macd_line > macd_signal:
                    analysis['macd_signal'] = 'Bullish'
                else:
                    analysis['macd_signal'] = 'Bearish'
            
            # Bollinger Bands analysis
            if all(col in data.columns for col in ['bb_upper', 'bb_lower']):
                bb_upper = data['bb_upper'].iloc[-1]
                bb_lower = data['bb_lower'].iloc[-1]
                
                if latest_close > bb_upper:
                    analysis['bb_position'] = 'Above Upper Band (Overbought)'
                elif latest_close < bb_lower:
                    analysis['bb_position'] = 'Below Lower Band (Oversold)'
                else:
                    analysis['bb_position'] = 'Within Bands (Normal)'
                    
        except Exception as e:
            logger.error(f"Error in trend analysis: {str(e)}")
            analysis['error'] = str(e)
        
        return analysis