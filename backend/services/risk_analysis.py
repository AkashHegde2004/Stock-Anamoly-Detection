"""
Risk Analysis Service
Comprehensive risk metrics calculation for stock analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional
import logging
from scipy import stats

logger = logging.getLogger(__name__)

class RiskAnalysisService:
    """
    Service for calculating various risk metrics and portfolio analysis
    
    Implements standard financial risk measures:
    - Volatility (rolling standard deviation)
    - Maximum Drawdown
    - Downside Risk
    - Value at Risk (VaR)
    - Sharpe-like ratios
    """
    
    def __init__(self, risk_free_rate: float = 0.05):
        """
        Initialize risk analysis service
        
        Args:
            risk_free_rate: Annual risk-free rate (default 5% for India)
        """
        self.risk_free_rate = risk_free_rate
    
    def calculate_comprehensive_risk_metrics(
        self, 
        df: pd.DataFrame,
        window: int = 252  # Trading days in a year
    ) -> Dict[str, float]:
        """
        Calculate comprehensive risk metrics for a stock
        
        Args:
            df: DataFrame with stock price data
            window: Rolling window for calculations (default: 1 year)
            
        Returns:
            Dictionary with risk metrics
        """
        try:
            # Calculate returns
            returns = df['Close'].pct_change().dropna()
            
            if len(returns) == 0:
                raise ValueError("No valid returns calculated")
            
            # Basic volatility metrics
            volatility_metrics = self._calculate_volatility_metrics(returns, window)
            
            # Drawdown metrics
            drawdown_metrics = self._calculate_drawdown_metrics(df['Close'])
            
            # Downside risk metrics
            downside_metrics = self._calculate_downside_risk_metrics(returns)
            
            # Value at Risk
            var_metrics = self._calculate_var_metrics(returns)
            
            # Risk-adjusted returns
            risk_adjusted_metrics = self._calculate_risk_adjusted_metrics(returns)
            
            # Combine all metrics
            all_metrics = {
                **volatility_metrics,
                **drawdown_metrics,
                **downside_metrics,
                **var_metrics,
                **risk_adjusted_metrics
            }
            
            logger.info("Successfully calculated comprehensive risk metrics")
            return all_metrics
            
        except Exception as e:
            logger.error(f"Error calculating risk metrics: {str(e)}")
            return {'error': str(e)}
    
    def _calculate_volatility_metrics(
        self, 
        returns: pd.Series, 
        window: int
    ) -> Dict[str, float]:
        """Calculate volatility-based risk metrics"""
        try:
            # Annualized volatility
            daily_vol = returns.std()
            annualized_vol = daily_vol * np.sqrt(252)
            
            # Rolling volatility
            rolling_vol = returns.rolling(window=min(window, len(returns))).std()
            current_vol = rolling_vol.iloc[-1] * np.sqrt(252) if not rolling_vol.empty else annualized_vol
            
            # Volatility of volatility (vol clustering measure)
            vol_of_vol = rolling_vol.std() * np.sqrt(252) if len(rolling_vol) > 1 else 0.0
            
            return {
                'volatility': float(annualized_vol),
                'current_volatility': float(current_vol),
                'volatility_of_volatility': float(vol_of_vol)
            }
            
        except Exception as e:
            logger.error(f"Error calculating volatility metrics: {str(e)}")
            return {'volatility': 0.0, 'current_volatility': 0.0, 'volatility_of_volatility': 0.0}
    
    def _calculate_drawdown_metrics(self, prices: pd.Series) -> Dict[str, float]:
        """Calculate drawdown-based risk metrics"""
        try:
            # Calculate running maximum
            running_max = prices.expanding().max()
            
            # Calculate drawdown
            drawdown = (prices - running_max) / running_max
            
            # Maximum drawdown
            max_drawdown = drawdown.min()
            
            # Current drawdown
            current_drawdown = drawdown.iloc[-1]
            
            # Average drawdown
            negative_drawdowns = drawdown[drawdown < 0]
            avg_drawdown = negative_drawdowns.mean() if len(negative_drawdowns) > 0 else 0.0
            
            # Drawdown duration (simplified)
            drawdown_periods = (drawdown < -0.05).sum()  # Periods with >5% drawdown
            
            return {
                'max_drawdown': float(abs(max_drawdown)),
                'current_drawdown': float(abs(current_drawdown)),
                'average_drawdown': float(abs(avg_drawdown)),
                'drawdown_periods': int(drawdown_periods)
            }
            
        except Exception as e:
            logger.error(f"Error calculating drawdown metrics: {str(e)}")
            return {'max_drawdown': 0.0, 'current_drawdown': 0.0, 'average_drawdown': 0.0, 'drawdown_periods': 0}
    
    def _calculate_downside_risk_metrics(self, returns: pd.Series) -> Dict[str, float]:
        """Calculate downside risk metrics"""
        try:
            # Downside deviation (semi-deviation)
            negative_returns = returns[returns < 0]
            downside_deviation = negative_returns.std() * np.sqrt(252) if len(negative_returns) > 0 else 0.0
            
            # Downside risk (below risk-free rate)
            daily_rf_rate = self.risk_free_rate / 252
            excess_returns = returns - daily_rf_rate
            negative_excess = excess_returns[excess_returns < 0]
            downside_risk = negative_excess.std() * np.sqrt(252) if len(negative_excess) > 0 else 0.0
            
            # Probability of loss
            prob_loss = len(negative_returns) / len(returns) if len(returns) > 0 else 0.0
            
            # Expected shortfall (average of worst 5% returns)
            worst_returns = returns.quantile(0.05)
            tail_returns = returns[returns <= worst_returns]
            expected_shortfall = abs(tail_returns.mean()) if len(tail_returns) > 0 else 0.0
            
            return {
                'downside_deviation': float(downside_deviation),
                'downside_risk': float(downside_risk),
                'probability_of_loss': float(prob_loss),
                'expected_shortfall': float(expected_shortfall)
            }
            
        except Exception as e:
            logger.error(f"Error calculating downside risk metrics: {str(e)}")
            return {'downside_deviation': 0.0, 'downside_risk': 0.0, 'probability_of_loss': 0.0, 'expected_shortfall': 0.0}
    
    def _calculate_var_metrics(self, returns: pd.Series) -> Dict[str, float]:
        """Calculate Value at Risk metrics"""
        try:
            # Historical VaR (95% and 99% confidence levels)
            var_95 = abs(returns.quantile(0.05))
            var_99 = abs(returns.quantile(0.01))
            
            # Parametric VaR (assuming normal distribution)
            mean_return = returns.mean()
            std_return = returns.std()
            
            # Z-scores for confidence levels
            z_95 = stats.norm.ppf(0.05)
            z_99 = stats.norm.ppf(0.01)
            
            parametric_var_95 = abs(mean_return + z_95 * std_return)
            parametric_var_99 = abs(mean_return + z_99 * std_return)
            
            # Conditional VaR (Expected Shortfall)
            cvar_95 = abs(returns[returns <= returns.quantile(0.05)].mean()) if len(returns[returns <= returns.quantile(0.05)]) > 0 else var_95
            
            return {
                'var_95': float(var_95),
                'var_99': float(var_99),
                'parametric_var_95': float(parametric_var_95),
                'parametric_var_99': float(parametric_var_99),
                'cvar_95': float(cvar_95)
            }
            
        except Exception as e:
            logger.error(f"Error calculating VaR metrics: {str(e)}")
            return {'var_95': 0.0, 'var_99': 0.0, 'parametric_var_95': 0.0, 'parametric_var_99': 0.0, 'cvar_95': 0.0}
    
    def _calculate_risk_adjusted_metrics(self, returns: pd.Series) -> Dict[str, float]:
        """Calculate risk-adjusted return metrics"""
        try:
            # Basic statistics
            mean_return = returns.mean() * 252  # Annualized
            std_return = returns.std() * np.sqrt(252)  # Annualized
            
            # Sharpe ratio
            daily_rf_rate = self.risk_free_rate / 252
            excess_returns = returns - daily_rf_rate
            sharpe_ratio = (excess_returns.mean() * 252) / (excess_returns.std() * np.sqrt(252)) if excess_returns.std() > 0 else 0.0
            
            # Sortino ratio (using downside deviation)
            negative_excess = excess_returns[excess_returns < 0]
            downside_std = negative_excess.std() * np.sqrt(252) if len(negative_excess) > 0 else std_return
            sortino_ratio = (excess_returns.mean() * 252) / downside_std if downside_std > 0 else 0.0
            
            # Calmar ratio (return / max drawdown)
            # We'll calculate a simplified version here
            max_dd = abs(returns.cumsum().expanding().max() - returns.cumsum()).max()
            calmar_ratio = mean_return / max_dd if max_dd > 0 else 0.0
            
            # Information ratio (simplified as Sharpe for single asset)
            information_ratio = sharpe_ratio
            
            # Skewness and Kurtosis
            skewness = returns.skew()
            kurtosis = returns.kurtosis()
            
            return {
                'mean_return': float(mean_return),
                'sharpe_ratio': float(sharpe_ratio),
                'sortino_ratio': float(sortino_ratio),
                'calmar_ratio': float(calmar_ratio),
                'information_ratio': float(information_ratio),
                'skewness': float(skewness),
                'kurtosis': float(kurtosis)
            }
            
        except Exception as e:
            logger.error(f"Error calculating risk-adjusted metrics: {str(e)}")
            return {'mean_return': 0.0, 'sharpe_ratio': 0.0, 'sortino_ratio': 0.0, 'calmar_ratio': 0.0, 'information_ratio': 0.0, 'skewness': 0.0, 'kurtosis': 0.0}
    
    def get_risk_interpretation(self, risk_metrics: Dict[str, float]) -> Dict[str, str]:
        """
        Provide interpretation of risk metrics
        
        Args:
            risk_metrics: Dictionary with calculated risk metrics
            
        Returns:
            Dictionary with risk interpretations
        """
        interpretations = {}
        
        try:
            # Volatility interpretation
            volatility = risk_metrics.get('volatility', 0)
            if volatility < 0.15:
                interpretations['volatility_level'] = 'Low'
            elif volatility < 0.25:
                interpretations['volatility_level'] = 'Moderate'
            elif volatility < 0.40:
                interpretations['volatility_level'] = 'High'
            else:
                interpretations['volatility_level'] = 'Very High'
            
            # Sharpe ratio interpretation
            sharpe = risk_metrics.get('sharpe_ratio', 0)
            if sharpe > 2.0:
                interpretations['sharpe_level'] = 'Excellent'
            elif sharpe > 1.0:
                interpretations['sharpe_level'] = 'Good'
            elif sharpe > 0.5:
                interpretations['sharpe_level'] = 'Acceptable'
            else:
                interpretations['sharpe_level'] = 'Poor'
            
            # Drawdown interpretation
            max_dd = risk_metrics.get('max_drawdown', 0)
            if max_dd < 0.10:
                interpretations['drawdown_level'] = 'Low'
            elif max_dd < 0.20:
                interpretations['drawdown_level'] = 'Moderate'
            elif max_dd < 0.35:
                interpretations['drawdown_level'] = 'High'
            else:
                interpretations['drawdown_level'] = 'Very High'
            
            # VaR interpretation
            var_95 = risk_metrics.get('var_95', 0)
            if var_95 < 0.02:
                interpretations['var_level'] = 'Low Risk'
            elif var_95 < 0.04:
                interpretations['var_level'] = 'Moderate Risk'
            elif var_95 < 0.06:
                interpretations['var_level'] = 'High Risk'
            else:
                interpretations['var_level'] = 'Very High Risk'
            
            # Overall risk assessment
            risk_score = (
                (volatility / 0.30) * 0.3 +
                (max_dd / 0.30) * 0.3 +
                (var_95 / 0.06) * 0.2 +
                (1 - min(max(sharpe, -2), 2) / 2) * 0.2
            )
            
            if risk_score < 0.5:
                interpretations['overall_risk'] = 'Conservative'
            elif risk_score < 1.0:
                interpretations['overall_risk'] = 'Moderate'
            elif risk_score < 1.5:
                interpretations['overall_risk'] = 'Aggressive'
            else:
                interpretations['overall_risk'] = 'Very Aggressive'
                
        except Exception as e:
            logger.error(f"Error interpreting risk metrics: {str(e)}")
            interpretations['error'] = str(e)
        
        return interpretations
    
    def calculate_portfolio_risk(
        self, 
        stocks_data: Dict[str, pd.DataFrame], 
        weights: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Calculate portfolio-level risk metrics
        
        Args:
            stocks_data: Dictionary of stock DataFrames
            weights: Dictionary of portfolio weights
            
        Returns:
            Dictionary with portfolio risk metrics
        """
        try:
            # Calculate returns for each stock
            returns_data = {}
            for ticker, df in stocks_data.items():
                returns_data[ticker] = df['Close'].pct_change().dropna()
            
            # Create returns matrix
            returns_df = pd.DataFrame(returns_data)
            returns_df = returns_df.dropna()
            
            if returns_df.empty:
                raise ValueError("No overlapping return data for portfolio calculation")
            
            # Calculate portfolio returns
            weight_array = np.array([weights.get(ticker, 0) for ticker in returns_df.columns])
            portfolio_returns = returns_df.dot(weight_array)
            
            # Calculate portfolio risk metrics
            portfolio_metrics = self.calculate_comprehensive_risk_metrics(
                pd.DataFrame({'Close': (1 + portfolio_returns).cumprod()})
            )
            
            # Add correlation matrix
            correlation_matrix = returns_df.corr()
            avg_correlation = correlation_matrix.values[np.triu_indices_from(correlation_matrix.values, k=1)].mean()
            
            portfolio_metrics['average_correlation'] = float(avg_correlation)
            portfolio_metrics['diversification_ratio'] = float(1 - avg_correlation) if avg_correlation < 1 else 0.0
            
            return portfolio_metrics
            
        except Exception as e:
            logger.error(f"Error calculating portfolio risk: {str(e)}")
            return {'error': str(e)}