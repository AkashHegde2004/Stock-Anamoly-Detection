"""
Stock Price Prediction Service
Handles LSTM-based price prediction with user-selectable horizons
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import logging

from models.price_prediction_lstm import PricePredictionLSTM
from schemas.stock_schemas import PredictionPoint, PredictionResponse, PredictionHorizon

# Try to import LSTM model, use fallback if not available
try:
    from models.price_prediction_lstm import PricePredictionLSTM
    LSTM_AVAILABLE = True
except ImportError as e:
    logger.warning(f"LSTM model not available: {e}. Using simple prediction fallback.")
    LSTM_AVAILABLE = False
    PricePredictionLSTM = None

logger = logging.getLogger(__name__)

class PredictionService:
    """
    Service for stock price prediction using LSTM models
    
    Features:
    - User-selectable prediction horizons (1, 7, 14, 30 days)
    - Confidence bands calculation
    - Model performance metrics
    - Future date generation
    """
    
    def __init__(self):
        self.models = {}  # Cache for trained models by horizon
        self.model_cache_size = 4  # Maximum number of cached models
    
    def predict_prices(
        self,
        df: pd.DataFrame,
        ticker: str,
        horizon: int,
        include_confidence_bands: bool = True,
        retrain_model: bool = False
    ) -> PredictionResponse:
        """
        Predict future stock prices
        
        Args:
            df: DataFrame with historical stock data
            ticker: Stock ticker symbol
            horizon: Prediction horizon in days
            include_confidence_bands: Whether to include confidence bands
            retrain_model: Whether to retrain the model
            
        Returns:
            PredictionResponse with predictions and metadata
        """
        try:
            logger.info(f"Predicting prices for {ticker} with {horizon}-day horizon")
            
            # Validate data
            if len(df) < 30:
                raise ValueError("Insufficient data for prediction (minimum 30 data points required)")
            
            if not LSTM_AVAILABLE:
                logger.info("Using simple trend-based prediction (LSTM not available)")
                return self._simple_prediction(df, ticker, horizon, include_confidence_bands)
            
            # Get or create model for this horizon
            model_key = f"horizon_{horizon}"
            
            if model_key not in self.models or retrain_model:
                logger.info(f"Training new model for {horizon}-day horizon")
                model = PricePredictionLSTM(
                    sequence_length=min(60, len(df) // 3),
                    prediction_horizon=horizon,
                    n_features=5  # Will be updated based on available features
                )
                
                # Train the model
                training_results = model.train(df, epochs=50, batch_size=16)
                
                # Cache the model
                self.models[model_key] = {
                    'model': model,
                    'training_results': training_results,
                    'trained_on': datetime.now()
                }
                
                # Limit cache size
                if len(self.models) > self.model_cache_size:
                    oldest_key = min(self.models.keys(), 
                                   key=lambda k: self.models[k]['trained_on'])
                    del self.models[oldest_key]
            
            else:
                logger.info(f"Using cached model for {horizon}-day horizon")
                model = self.models[model_key]['model']
                training_results = self.models[model_key]['training_results']
            
            # Make predictions
            predictions, lower_bounds, upper_bounds = model.predict(
                df, 
                include_confidence_bands=include_confidence_bands
            )
            
            # Generate future dates
            last_date = df.index[-1]
            future_dates = self._generate_future_dates(last_date, horizon)
            
            # Calculate volatility for reality constraints
            recent_returns = df['Close'].pct_change().tail(30).dropna()
            daily_vol = recent_returns.std()
            if pd.isna(daily_vol) or daily_vol == 0:
                daily_vol = 0.02 # fallback 2% daily vol
            
            last_actual_price = float(df['Close'].iloc[-1])

            # Create prediction points
            prediction_points = []
            
            if horizon == 1:
                raw_pred = float(predictions[-1])
                # Cap the move to +/- 3 std deviations of daily volatility
                max_move = 3 * daily_vol
                constrained_pred = max(last_actual_price * (1 - max_move), min(last_actual_price * (1 + max_move), raw_pred))
                
                pred_point = PredictionPoint(
                    date=future_dates[0],
                    predicted_price=constrained_pred,
                    confidence_lower=float(lower_bounds[-1]) if lower_bounds is not None else None,
                    confidence_upper=float(upper_bounds[-1]) if upper_bounds is not None else None
                )
                prediction_points.append(pred_point)
            else:
                # Multi-step predictions
                last_prediction = predictions[-1]  # Get the last prediction sequence
                last_lower = lower_bounds[-1] if lower_bounds is not None else None
                last_upper = upper_bounds[-1] if upper_bounds is not None else None
                
                # Blend the prediction towards actual price at the start, and apply volatility caps
                current_price_anchor = last_actual_price
                for i in range(horizon):
                    # Max allowed move from the original price, expanding by sqrt(time)
                    max_move = 2.5 * daily_vol * np.sqrt(i + 1)
                    raw_pred = float(last_prediction[i])
                    
                    # Dampen extreme jumps (LSTM noise) by blending it with continuous price
                    blended_pred = (raw_pred * 0.4) + (current_price_anchor * 0.6)
                    
                    # Constrain to statistically realistic bounds
                    upper_limit = last_actual_price * (1 + max_move)
                    lower_limit = last_actual_price * (1 - max_move)
                    constrained_pred = max(lower_limit, min(upper_limit, blended_pred))
                    
                    pred_point = PredictionPoint(
                        date=future_dates[i],
                        predicted_price=constrained_pred,
                        confidence_lower=float(last_lower[i]) if last_lower is not None else None,
                        confidence_upper=float(last_upper[i]) if last_upper is not None else None
                    )
                    prediction_points.append(pred_point)
                    # Update anchor smoothly
                    current_price_anchor = constrained_pred
            
            # Get model metrics
            model_metrics = {
                'training_loss': training_results.get('final_loss', 0.0),
                'validation_loss': training_results.get('final_val_loss', 0.0),
                'training_mse': training_results.get('train_mse', 0.0),
                'training_mae': training_results.get('train_mae', 0.0),
                'epochs_trained': training_results.get('epochs_trained', 0),
                'sequence_length': training_results.get('sequence_length', 60),
                'n_features': training_results.get('n_features', 5)
            }
            
            # Get last actual price
            last_actual_price = float(df['Close'].iloc[-1])
            
            response = PredictionResponse(
                ticker=ticker,
                horizon_days=horizon,
                predictions=prediction_points,
                model_metrics=model_metrics,
                last_actual_price=last_actual_price
            )
            
            logger.info(f"Successfully generated {len(prediction_points)} predictions for {ticker}")
            return response
            
        except Exception as e:
            logger.error(f"Error predicting prices: {str(e)}")
            raise
    
    def _simple_prediction(
        self,
        df: pd.DataFrame,
        ticker: str,
        horizon: int,
        include_confidence_bands: bool = True
    ) -> PredictionResponse:
        """
        Simple trend-based prediction fallback when LSTM is not available
        """
        try:
            # Calculate recent trend using linear regression
            recent_data = df.tail(30)  # Use last 30 days
            prices = recent_data['Close'].values
            days = np.arange(len(prices))
            
            # Fit linear trend
            from sklearn.linear_model import LinearRegression
            reg = LinearRegression()
            reg.fit(days.reshape(-1, 1), prices)
            
            # Calculate volatility for confidence bands
            returns = recent_data['Close'].pct_change().dropna()
            volatility = returns.std() * np.sqrt(252)  # Annualized volatility
            
            # Generate future dates
            last_date = df.index[-1]
            future_dates = self._generate_future_dates(last_date, horizon)
            
            # Make predictions
            prediction_points = []
            last_price = float(df['Close'].iloc[-1])
            
            for i in range(horizon):
                # Simple trend continuation with dampening to prevent linear runaway
                dampening_factor = 1.0 / (1.0 + (i * 0.1))
                trend_factor = reg.coef_[0] * (i + 1) * dampening_factor
                
                raw_predicted_price = last_price + trend_factor
                
                # Volatility-based realism caps
                max_move = 2.5 * (volatility / np.sqrt(252)) * np.sqrt(i + 1)
                upper_limit = last_price * (1 + max_move)
                lower_limit = last_price * (1 - max_move)
                
                predicted_price = max(lower_limit, min(upper_limit, raw_predicted_price))
                
                # Add confidence bands based on volatility
                if include_confidence_bands:
                    confidence_range = predicted_price * (volatility / np.sqrt(252)) * 1.5 * np.sqrt(i + 1)
                    confidence_lower = predicted_price - confidence_range
                    confidence_upper = predicted_price + confidence_range
                else:
                    confidence_lower = None
                    confidence_upper = None
                
                pred_point = PredictionPoint(
                    date=future_dates[i],
                    predicted_price=float(predicted_price),
                    confidence_lower=float(confidence_lower) if confidence_lower is not None else None,
                    confidence_upper=float(confidence_upper) if confidence_upper is not None else None
                )
                prediction_points.append(pred_point)
            
            # Simple model metrics
            model_metrics = {
                'method': 'Linear Trend',
                'trend_slope': float(reg.coef_[0]),
                'r_squared': float(reg.score(days.reshape(-1, 1), prices)),
                'volatility': float(volatility),
                'data_points_used': len(recent_data)
            }
            
            response = PredictionResponse(
                ticker=ticker,
                horizon_days=horizon,
                predictions=prediction_points,
                model_metrics=model_metrics,
                last_actual_price=last_price
            )
            
            logger.info(f"Generated simple trend predictions for {ticker}")
            return response
            
        except Exception as e:
            logger.error(f"Error in simple prediction: {str(e)}")
            raise
    
    def _generate_future_dates(self, last_date: pd.Timestamp, horizon: int) -> List[datetime]:
        """
        Generate future business dates for predictions
        
        Args:
            last_date: Last date in the historical data
            horizon: Number of days to predict
            
        Returns:
            List of future datetime objects
        """
        future_dates = []
        current_date = last_date
        
        days_added = 0
        while days_added < horizon:
            current_date += timedelta(days=1)
            
            # Skip weekends (assuming stock market is closed)
            if current_date.weekday() < 5:  # Monday = 0, Friday = 4
                future_dates.append(current_date.to_pydatetime())
                days_added += 1
        
        return future_dates
    
    def get_prediction_accuracy(
        self,
        df: pd.DataFrame,
        horizon: int,
        test_size: int = 30
    ) -> Dict[str, float]:
        """
        Evaluate prediction accuracy using historical data
        
        Args:
            df: DataFrame with stock data
            horizon: Prediction horizon to evaluate
            test_size: Number of recent data points to use for testing
            
        Returns:
            Dictionary with accuracy metrics
        """
        try:
            if len(df) < test_size + 100:
                raise ValueError("Insufficient data for accuracy evaluation")
            
            # Split data
            train_data = df.iloc[:-test_size]
            test_data = df.iloc[-test_size:]
            
            # Train model on training data
            model = PricePredictionLSTM(
                sequence_length=min(60, len(train_data) // 3),
                prediction_horizon=horizon
            )
            
            model.train(train_data, epochs=30, batch_size=16)
            
            # Evaluate on test data
            metrics = model.evaluate_model(test_data)
            
            # Add additional metrics
            predictions, _, _ = model.predict(test_data, include_confidence_bands=False)
            
            if horizon == 1:
                actual_prices = test_data['Close'].iloc[model.sequence_length:].values
                pred_prices = predictions
            else:
                # For multi-step, compare only the first prediction of each sequence
                actual_prices = test_data['Close'].iloc[model.sequence_length:].values
                pred_prices = predictions[:, 0] if len(predictions.shape) > 1 else predictions
            
            # Calculate percentage error
            if len(actual_prices) > 0 and len(pred_prices) > 0:
                min_len = min(len(actual_prices), len(pred_prices))
                actual_prices = actual_prices[:min_len]
                pred_prices = pred_prices[:min_len]
                
                percentage_errors = np.abs((actual_prices - pred_prices) / actual_prices) * 100
                mean_percentage_error = np.mean(percentage_errors)
                
                metrics['mean_percentage_error'] = float(mean_percentage_error)
                metrics['accuracy_within_5_percent'] = float(np.mean(percentage_errors <= 5.0))
                metrics['accuracy_within_10_percent'] = float(np.mean(percentage_errors <= 10.0))
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error evaluating prediction accuracy: {str(e)}")
            return {'error': str(e)}
    
    def get_model_explanation(self, horizon: int) -> Dict[str, str]:
        """
        Get explanation of the prediction model and methodology
        
        Args:
            horizon: Prediction horizon
            
        Returns:
            Dictionary with model explanation
        """
        return {
            'model_type': 'LSTM (Long Short-Term Memory)',
            'architecture': 'Multi-layer LSTM with dropout regularization',
            'input_features': 'OHLCV data + technical indicators (when available)',
            'sequence_length': '60 days of historical data for pattern recognition',
            'prediction_method': f'{horizon}-step ahead prediction',
            'confidence_bands': 'Calculated using rolling volatility and statistical confidence intervals',
            'training_approach': 'Supervised learning with time series cross-validation',
            'optimization': 'Adam optimizer with early stopping to prevent overfitting',
            'assumptions': [
                'Historical patterns contain predictive information',
                'Market behavior has some degree of continuity',
                'Technical indicators provide additional signal',
                'Volatility can be estimated from historical data'
            ],
            'limitations': [
                'Cannot predict black swan events or major market disruptions',
                'Accuracy decreases with longer prediction horizons',
                'Performance depends on market regime stability',
                'Past performance does not guarantee future results'
            ]
        }
    
    def clear_model_cache(self):
        """Clear all cached models"""
        self.models.clear()
        logger.info("Model cache cleared")
    
    def get_model_info(self, ticker: str) -> Optional[Dict]:
        """Get information about cached models for a ticker"""
        if not LSTM_AVAILABLE:
            return {
                'method': 'Simple Linear Trend',
                'description': 'Fallback prediction using linear regression on recent price trends',
                'lstm_available': False
            }
        
        cached_info = self.get_cached_models_info()
        if cached_info:
            return {
                'lstm_available': True,
                'cached_models': cached_info
            }
        return None
        """Get information about cached models"""
        info = {}
        for key, model_data in self.models.items():
            info[key] = {
                'trained_on': model_data['trained_on'].isoformat(),
                'training_loss': model_data['training_results'].get('final_loss', 0.0),
                'validation_loss': model_data['training_results'].get('final_val_loss', 0.0)
            }
        return info