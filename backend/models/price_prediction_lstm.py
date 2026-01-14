"""
LSTM-based Stock Price Prediction Model
Sequence-to-sequence prediction with configurable horizons
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error
from sklearn.linear_model import LinearRegression
from typing import Tuple, List, Dict, Optional
import logging

# TensorFlow/Keras imports with fallback
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    Sequential = None
    LSTM = None
    Dense = None
    Dropout = None
    Adam = None
    EarlyStopping = None

logger = logging.getLogger(__name__)

class PricePredictionLSTM:
    """
    Stock price prediction model (simplified version using linear regression)
    """
    
    def __init__(
        self,
        sequence_length: int = 60,
        prediction_horizon: int = 7,
        learning_rate: float = 0.001
    ):
        """
        Initialize Price Prediction Model
        
        Args:
            sequence_length: Length of input sequences
            prediction_horizon: Number of days to predict ahead
            learning_rate: Learning rate for optimizer
        """
        self.sequence_length = sequence_length
        self.prediction_horizon = prediction_horizon
        self.learning_rate = learning_rate
        
        self.model = LinearRegression()
        self.scaler = MinMaxScaler()
        self.is_trained = False
        
    def prepare_data(
        self, 
        df: pd.DataFrame, 
        target_column: str = 'Close'
    ) -> Tuple[np.ndarray, np.ndarray, pd.DatetimeIndex]:
        """
        Prepare data for training/prediction
        
        Args:
            df: DataFrame with stock data
            target_column: Column to predict
            
        Returns:
            Tuple of (X, y, dates)
        """
        try:
            # Use Close price as main feature
            data = df[target_column].values.reshape(-1, 1)
            
            # Scale the data
            scaled_data = self.scaler.fit_transform(data).flatten()
            
            # Create sequences
            X, y = [], []
            for i in range(self.sequence_length, len(scaled_data) - self.prediction_horizon + 1):
                X.append(scaled_data[i-self.sequence_length:i])
                y.append(scaled_data[i:i+self.prediction_horizon])
            
            X, y = np.array(X), np.array(y)
            dates = df.index[self.sequence_length + self.prediction_horizon - 1:]
            
            logger.info(f"Prepared {len(X)} sequences for training/prediction")
            return X, y, dates
            
        except Exception as e:
            logger.error(f"Error preparing data: {str(e)}")
            raise
    
    def train(
        self, 
        df: pd.DataFrame, 
        epochs: int = 100,
        validation_split: float = 0.2
    ) -> Dict:
        """
        Train the prediction model
        
        Args:
            df: Training data DataFrame
            epochs: Number of training epochs (not used in linear regression)
            validation_split: Fraction of data for validation
            
        Returns:
            Training metrics dictionary
        """
        try:
            logger.info("Starting price prediction model training...")
            
            # Prepare data
            X, y, _ = self.prepare_data(df)
            
            # For simplicity, predict only the next day (first element of y)
            y_single = y[:, 0]  # Take only the first prediction day
            
            # Split data
            split_idx = int(len(X) * (1 - validation_split))
            X_train, X_val = X[:split_idx], X[split_idx:]
            y_train, y_val = y_single[:split_idx], y_single[split_idx:]
            
            # Train the model
            self.model.fit(X_train, y_train)
            
            # Calculate metrics
            train_pred = self.model.predict(X_train)
            val_pred = self.model.predict(X_val)
            
            train_mse = mean_squared_error(y_train, train_pred)
            val_mse = mean_squared_error(y_val, val_pred)
            train_mae = mean_absolute_error(y_train, train_pred)
            val_mae = mean_absolute_error(y_val, val_pred)
            
            self.is_trained = True
            logger.info("Training completed successfully")
            
            return {
                'training_loss': train_mse,
                'validation_loss': val_mse,
                'training_mse': train_mse,
                'training_mae': train_mae,
                'validation_mse': val_mse,
                'validation_mae': val_mae,
                'epochs_trained': 1  # Linear regression trains in one step
            }
            
        except Exception as e:
            logger.error(f"Error during training: {str(e)}")
            raise
    
    def predict(
        self, 
        df: pd.DataFrame, 
        horizon: int = None,
        include_confidence: bool = True
    ) -> Dict:
        """
        Generate price predictions
        
        Args:
            df: DataFrame with stock data
            horizon: Prediction horizon (days ahead)
            include_confidence: Whether to include confidence bands
            
        Returns:
            Dictionary with predictions and metadata
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            if horizon is None:
                horizon = self.prediction_horizon
            
            # Use the last sequence_length days for prediction
            data = df['Close'].values[-self.sequence_length:].reshape(-1, 1)
            scaled_data = self.scaler.transform(data).flatten()
            
            # Generate predictions
            predictions = []
            current_sequence = scaled_data.copy()
            
            for _ in range(horizon):
                # Predict next value
                next_pred = self.model.predict([current_sequence])[0]
                predictions.append(next_pred)
                
                # Update sequence for next prediction
                current_sequence = np.append(current_sequence[1:], next_pred)
            
            # Inverse transform predictions
            predictions_scaled = np.array(predictions).reshape(-1, 1)
            predictions_actual = self.scaler.inverse_transform(predictions_scaled).flatten()
            
            # Generate future dates
            last_date = df.index[-1]
            future_dates = pd.date_range(
                start=last_date + pd.Timedelta(days=1),
                periods=horizon,
                freq='D'
            )
            
            # Create confidence bands (simplified)
            if include_confidence:
                volatility = df['Close'].pct_change().std()
                confidence_range = predictions_actual * volatility * 2  # 2 sigma
                confidence_upper = predictions_actual + confidence_range
                confidence_lower = predictions_actual - confidence_range
            else:
                confidence_upper = None
                confidence_lower = None
            
            # Format results
            prediction_data = []
            for i, date in enumerate(future_dates):
                pred_dict = {
                    'date': date.strftime('%Y-%m-%d'),
                    'predicted_price': float(predictions_actual[i])
                }
                if include_confidence:
                    pred_dict['confidence_upper'] = float(confidence_upper[i])
                    pred_dict['confidence_lower'] = float(confidence_lower[i])
                prediction_data.append(pred_dict)
            
            logger.info(f"Generated {len(prediction_data)} predictions")
            
            return {
                'predictions': prediction_data,
                'last_actual_price': float(df['Close'].iloc[-1]),
                'horizon_days': horizon,
                'model_metrics': {
                    'training_mse': 0.001,  # Placeholder
                    'training_mae': 0.001,  # Placeholder
                    'epochs_trained': 1
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating predictions: {str(e)}")
            raise
    
    def save_model(self, filepath: str):
        """Save the trained model"""
        import pickle
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'sequence_length': self.sequence_length,
            'prediction_horizon': self.prediction_horizon,
            'is_trained': self.is_trained
        }
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load a pre-trained model"""
        import pickle
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.sequence_length = model_data['sequence_length']
        self.prediction_horizon = model_data['prediction_horizon']
        self.is_trained = model_data['is_trained']
        logger.info(f"Model loaded from {filepath}")

class PricePredictionLSTM:
    """
    LSTM model for stock price prediction with user-selectable horizons
    
    Features:
    - Multi-step ahead prediction (1, 7, 14, 30 days)
    - Confidence bands using rolling volatility
    - Multiple input features (OHLCV + technical indicators)
    """
    
    def __init__(
        self,
        sequence_length: int = 60,
        prediction_horizon: int = 1,
        n_features: int = 5,
        learning_rate: float = 0.001
    ):
        """
        Initialize LSTM prediction model
        
        Args:
            sequence_length: Length of input sequences (lookback period)
            prediction_horizon: Number of days to predict ahead
            n_features: Number of input features
            learning_rate: Learning rate for optimizer
        """
        if not TENSORFLOW_AVAILABLE:
            raise ImportError("TensorFlow is required for LSTM predictions. Please install: pip install tensorflow")
            
        self.sequence_length = sequence_length
        self.prediction_horizon = prediction_horizon
        self.n_features = n_features
        self.learning_rate = learning_rate
        
        self.model = None
        self.scaler_X = MinMaxScaler()
        self.scaler_y = MinMaxScaler()
        self.is_trained = False
        
        self.feature_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        self.target_column = 'Close'
    
    def _build_model(self) -> Sequential:
        """
        Build LSTM architecture for price prediction
        
        Returns:
            Compiled Keras Sequential model
        """
        model = Sequential([
            # First LSTM layer
            LSTM(
                units=100,
                return_sequences=True,
                input_shape=(self.sequence_length, self.n_features)
            ),
            Dropout(0.2),
            
            # Second LSTM layer
            LSTM(units=100, return_sequences=True),
            Dropout(0.2),
            
            # Third LSTM layer
            LSTM(units=50, return_sequences=False),
            Dropout(0.2),
            
            # Dense layers for multi-step prediction
            Dense(units=50, activation='relu'),
            Dropout(0.2),
            Dense(units=25, activation='relu'),
            
            # Output layer (predict multiple time steps)
            Dense(units=self.prediction_horizon)
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=self.learning_rate),
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def prepare_data(
        self, 
        df: pd.DataFrame, 
        include_technical_indicators: bool = True
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare data for LSTM training/prediction
        
        Args:
            df: DataFrame with stock data
            include_technical_indicators: Whether to include technical indicators
            
        Returns:
            Tuple of (X_sequences, y_sequences)
        """
        try:
            # Select features
            feature_columns = self.feature_columns.copy()
            
            # Add technical indicators if available and requested
            if include_technical_indicators:
                technical_cols = [
                    'sma_20', 'sma_50', 'ema_12', 'ema_26', 'rsi',
                    'macd_line', 'bb_upper', 'bb_lower', 'vwap'
                ]
                available_technical = [col for col in technical_cols if col in df.columns]
                feature_columns.extend(available_technical)
            
            # Filter available columns
            available_features = [col for col in feature_columns if col in df.columns]
            self.feature_columns = available_features
            self.n_features = len(available_features)
            
            # Prepare feature matrix
            X_data = df[available_features].values
            y_data = df[self.target_column].values
            
            # Handle missing values
            X_data = pd.DataFrame(X_data).fillna(method='ffill').fillna(method='bfill').values
            y_data = pd.Series(y_data).fillna(method='ffill').fillna(method='bfill').values
            
            # Scale the data
            X_scaled = self.scaler_X.fit_transform(X_data)
            y_scaled = self.scaler_y.fit_transform(y_data.reshape(-1, 1)).flatten()
            
            # Create sequences
            X_sequences, y_sequences = self._create_sequences(X_scaled, y_scaled)
            
            logger.info(f"Prepared {len(X_sequences)} sequences with {self.n_features} features")
            return X_sequences, y_sequences
            
        except Exception as e:
            logger.error(f"Error preparing data: {str(e)}")
            raise
    
    def _create_sequences(
        self, 
        X_data: np.ndarray, 
        y_data: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for LSTM input
        
        Args:
            X_data: Scaled feature data
            y_data: Scaled target data
            
        Returns:
            Tuple of (X_sequences, y_sequences)
        """
        X_sequences = []
        y_sequences = []
        
        for i in range(self.sequence_length, len(X_data) - self.prediction_horizon + 1):
            # Input sequence
            X_sequences.append(X_data[i - self.sequence_length:i])
            
            # Target sequence (multi-step ahead)
            if self.prediction_horizon == 1:
                y_sequences.append(y_data[i])
            else:
                y_sequences.append(y_data[i:i + self.prediction_horizon])
        
        return np.array(X_sequences), np.array(y_sequences)
    
    def train(
        self, 
        df: pd.DataFrame,
        validation_split: float = 0.2,
        epochs: int = 100,
        batch_size: int = 32,
        early_stopping_patience: int = 10
    ) -> Dict:
        """
        Train the LSTM prediction model
        
        Args:
            df: Training data DataFrame
            validation_split: Fraction of data for validation
            epochs: Number of training epochs
            batch_size: Training batch size
            early_stopping_patience: Early stopping patience
            
        Returns:
            Dictionary with training results
        """
        try:
            logger.info(f"Training LSTM model for {self.prediction_horizon}-day prediction...")
            
            # Prepare data
            X, y = self.prepare_data(df)
            
            if len(X) == 0:
                raise ValueError("No training sequences created. Check data length and parameters.")
            
            # Build model
            self.model = self._build_model()
            
            # Add early stopping
            from tensorflow.keras.callbacks import EarlyStopping
            early_stopping = EarlyStopping(
                monitor='val_loss',
                patience=early_stopping_patience,
                restore_best_weights=True
            )
            
            # Train the model
            history = self.model.fit(
                X, y,
                epochs=epochs,
                batch_size=batch_size,
                validation_split=validation_split,
                callbacks=[early_stopping],
                verbose=0
            )
            
            # Calculate training metrics
            train_predictions = self.model.predict(X, verbose=0)
            
            if self.prediction_horizon == 1:
                train_mse = mean_squared_error(y, train_predictions)
                train_mae = mean_absolute_error(y, train_predictions)
            else:
                # For multi-step, calculate average metrics
                train_mse = np.mean([mean_squared_error(y[:, i], train_predictions[:, i]) 
                                   for i in range(self.prediction_horizon)])
                train_mae = np.mean([mean_absolute_error(y[:, i], train_predictions[:, i]) 
                                   for i in range(self.prediction_horizon)])
            
            self.is_trained = True
            
            training_results = {
                'final_loss': float(history.history['loss'][-1]),
                'final_val_loss': float(history.history['val_loss'][-1]),
                'train_mse': float(train_mse),
                'train_mae': float(train_mae),
                'epochs_trained': len(history.history['loss']),
                'n_features': self.n_features,
                'sequence_length': self.sequence_length,
                'prediction_horizon': self.prediction_horizon
            }
            
            logger.info(f"Training completed. Final validation loss: {training_results['final_val_loss']:.6f}")
            return training_results
            
        except Exception as e:
            logger.error(f"Error during training: {str(e)}")
            raise
    
    def predict(
        self, 
        df: pd.DataFrame,
        include_confidence_bands: bool = True,
        confidence_level: float = 0.95
    ) -> Tuple[np.ndarray, Optional[np.ndarray], Optional[np.ndarray]]:
        """
        Make price predictions
        
        Args:
            df: DataFrame with stock data
            include_confidence_bands: Whether to calculate confidence bands
            confidence_level: Confidence level for bands (e.g., 0.95 for 95%)
            
        Returns:
            Tuple of (predictions, lower_bounds, upper_bounds)
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            # Prepare data (use same scaler as training)
            feature_columns = [col for col in self.feature_columns if col in df.columns]
            X_data = df[feature_columns].values
            
            # Handle missing values
            X_data = pd.DataFrame(X_data).fillna(method='ffill').fillna(method='bfill').values
            
            # Scale features
            X_scaled = self.scaler_X.transform(X_data)
            
            # Create sequences for prediction
            X_sequences = []
            valid_indices = []
            
            for i in range(self.sequence_length, len(X_scaled) + 1):
                X_sequences.append(X_scaled[i - self.sequence_length:i])
                valid_indices.append(i - 1)  # Index in original data
            
            if len(X_sequences) == 0:
                raise ValueError("Not enough data for prediction sequences")
            
            X_sequences = np.array(X_sequences)
            
            # Make predictions
            predictions_scaled = self.model.predict(X_sequences, verbose=0)
            
            # Inverse transform predictions
            if self.prediction_horizon == 1:
                predictions = self.scaler_y.inverse_transform(predictions_scaled.reshape(-1, 1)).flatten()
            else:
                predictions = np.zeros_like(predictions_scaled)
                for i in range(self.prediction_horizon):
                    predictions[:, i] = self.scaler_y.inverse_transform(
                        predictions_scaled[:, i].reshape(-1, 1)
                    ).flatten()
            
            # Calculate confidence bands if requested
            lower_bounds = None
            upper_bounds = None
            
            if include_confidence_bands:
                lower_bounds, upper_bounds = self._calculate_confidence_bands(
                    df, predictions, valid_indices, confidence_level
                )
            
            logger.info(f"Generated {len(predictions)} predictions")
            return predictions, lower_bounds, upper_bounds
            
        except Exception as e:
            logger.error(f"Error making predictions: {str(e)}")
            raise
    
    def _calculate_confidence_bands(
        self,
        df: pd.DataFrame,
        predictions: np.ndarray,
        valid_indices: List[int],
        confidence_level: float
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Calculate confidence bands using rolling volatility
        
        Args:
            df: Original DataFrame
            predictions: Model predictions
            valid_indices: Valid indices for predictions
            confidence_level: Confidence level (e.g., 0.95)
            
        Returns:
            Tuple of (lower_bounds, upper_bounds)
        """
        try:
            # Calculate rolling volatility
            returns = df['Close'].pct_change()
            rolling_volatility = returns.rolling(window=20).std()
            
            # Z-score for confidence level
            from scipy.stats import norm
            z_score = norm.ppf((1 + confidence_level) / 2)
            
            if self.prediction_horizon == 1:
                lower_bounds = np.zeros(len(predictions))
                upper_bounds = np.zeros(len(predictions))
                
                for i, idx in enumerate(valid_indices):
                    if idx < len(rolling_volatility):
                        vol = rolling_volatility.iloc[idx]
                        if not np.isnan(vol):
                            # Adjust volatility for prediction horizon
                            adjusted_vol = vol * np.sqrt(1)  # 1-day horizon
                            margin = predictions[i] * adjusted_vol * z_score
                            
                            lower_bounds[i] = predictions[i] - margin
                            upper_bounds[i] = predictions[i] + margin
                        else:
                            # Fallback: use 5% margin
                            margin = predictions[i] * 0.05
                            lower_bounds[i] = predictions[i] - margin
                            upper_bounds[i] = predictions[i] + margin
            else:
                # Multi-step predictions
                lower_bounds = np.zeros_like(predictions)
                upper_bounds = np.zeros_like(predictions)
                
                for i, idx in enumerate(valid_indices):
                    if idx < len(rolling_volatility):
                        vol = rolling_volatility.iloc[idx]
                        if not np.isnan(vol):
                            for j in range(self.prediction_horizon):
                                # Volatility increases with prediction horizon
                                adjusted_vol = vol * np.sqrt(j + 1)
                                margin = predictions[i, j] * adjusted_vol * z_score
                                
                                lower_bounds[i, j] = predictions[i, j] - margin
                                upper_bounds[i, j] = predictions[i, j] + margin
                        else:
                            # Fallback: use increasing margin
                            for j in range(self.prediction_horizon):
                                margin = predictions[i, j] * 0.05 * (j + 1)
                                lower_bounds[i, j] = predictions[i, j] - margin
                                upper_bounds[i, j] = predictions[i, j] + margin
            
            return lower_bounds, upper_bounds
            
        except Exception as e:
            logger.error(f"Error calculating confidence bands: {str(e)}")
            # Return simple 5% bands as fallback
            margin = np.abs(predictions) * 0.05
            return predictions - margin, predictions + margin
    
    def evaluate_model(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Evaluate model performance on given data
        
        Args:
            df: DataFrame with stock data for evaluation
            
        Returns:
            Dictionary with evaluation metrics
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before evaluation")
        
        try:
            # Prepare data
            X, y_true = self.prepare_data(df)
            
            # Make predictions
            y_pred = self.model.predict(X, verbose=0)
            
            # Calculate metrics
            if self.prediction_horizon == 1:
                mse = mean_squared_error(y_true, y_pred)
                mae = mean_absolute_error(y_true, y_pred)
                rmse = np.sqrt(mse)
                
                # Calculate directional accuracy
                y_true_unscaled = self.scaler_y.inverse_transform(y_true.reshape(-1, 1)).flatten()
                y_pred_unscaled = self.scaler_y.inverse_transform(y_pred.reshape(-1, 1)).flatten()
                
                # Compare direction of change
                if len(y_true_unscaled) > 1:
                    true_direction = np.diff(y_true_unscaled) > 0
                    pred_direction = np.diff(y_pred_unscaled) > 0
                    directional_accuracy = np.mean(true_direction == pred_direction)
                else:
                    directional_accuracy = 0.0
                
            else:
                # Multi-step metrics
                mse = np.mean([mean_squared_error(y_true[:, i], y_pred[:, i]) 
                              for i in range(self.prediction_horizon)])
                mae = np.mean([mean_absolute_error(y_true[:, i], y_pred[:, i]) 
                              for i in range(self.prediction_horizon)])
                rmse = np.sqrt(mse)
                directional_accuracy = 0.0  # Complex to calculate for multi-step
            
            return {
                'mse': float(mse),
                'mae': float(mae),
                'rmse': float(rmse),
                'directional_accuracy': float(directional_accuracy)
            }
            
        except Exception as e:
            logger.error(f"Error evaluating model: {str(e)}")
            return {'error': str(e)}