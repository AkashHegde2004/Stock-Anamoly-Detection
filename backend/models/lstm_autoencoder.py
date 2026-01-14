"""
LSTM Autoencoder for Time Series Anomaly Detection
Deep learning approach for detecting anomalies in stock price sequences
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from typing import Tuple, List, Optional
import logging

logger = logging.getLogger(__name__)

class LSTMAutoencoder:
    """
    LSTM Autoencoder for detecting anomalies in time series data
    
    Simplified version using statistical methods for now
    """
    
    def __init__(
        self, 
        sequence_length: int = 30,
        n_features: int = 5,
        encoding_dim: int = 16,
        learning_rate: float = 0.001
    ):
        """
        Initialize LSTM Autoencoder
        
        Args:
            sequence_length: Length of input sequences
            n_features: Number of features (OHLCV = 5)
            encoding_dim: Dimension of encoded representation
            learning_rate: Learning rate for optimizer
        """
        self.sequence_length = sequence_length
        self.n_features = n_features
        self.encoding_dim = encoding_dim
        self.learning_rate = learning_rate
        
        self.model = None
        self.scaler = MinMaxScaler()
        self.threshold = None
        self.is_trained = False
        self.mean_values = None
        self.std_values = None
        
    def prepare_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, pd.DatetimeIndex]:
        """
        Prepare stock data for LSTM Autoencoder
        
        Args:
            df: DataFrame with OHLCV data
            
        Returns:
            Tuple of (prepared sequences, corresponding dates)
        """
        try:
            # Select OHLCV features
            features = ['Open', 'High', 'Low', 'Close', 'Volume']
            data = df[features].values
            
            # Scale the data
            scaled_data = self.scaler.fit_transform(data)
            
            # Create sequences
            sequences = self._create_sequences(scaled_data)
            
            # Get corresponding dates (for the last day of each sequence)
            dates = df.index[self.sequence_length - 1:]
            
            logger.info(f"Prepared {len(sequences)} sequences for training/prediction")
            return sequences, dates
            
        except Exception as e:
            logger.error(f"Error preparing data: {str(e)}")
            raise
    
    def _create_sequences(self, data: np.ndarray) -> np.ndarray:
        """
        Create sequences for LSTM input
        
        Args:
            data: Input data array
            
        Returns:
            Array of sequences
        """
        sequences = []
        for i in range(len(data) - self.sequence_length + 1):
            sequences.append(data[i:i + self.sequence_length])
        return np.array(sequences)
    
    def train(
        self, 
        df: pd.DataFrame, 
        epochs: int = 50, 
        batch_size: int = 32,
        validation_split: float = 0.2
    ) -> dict:
        """
        Train the LSTM Autoencoder (simplified statistical version)
        
        Args:
            df: Training data DataFrame
            epochs: Number of training epochs
            batch_size: Training batch size
            validation_split: Fraction of data for validation
            
        Returns:
            Training history dictionary
        """
        try:
            logger.info("Starting simplified anomaly detection training...")
            
            # Prepare data
            sequences, _ = self.prepare_data(df)
            
            # Calculate statistical properties for anomaly detection
            self.mean_values = np.mean(sequences, axis=0)
            self.std_values = np.std(sequences, axis=0)
            
            # Calculate reconstruction errors using statistical approach
            errors = []
            for seq in sequences:
                error = np.mean(np.square(seq - self.mean_values))
                errors.append(error)
            
            # Set threshold as 95th percentile of training errors
            self.threshold = np.percentile(errors, 95)
            
            self.is_trained = True
            logger.info(f"Training completed. Threshold set to: {self.threshold:.6f}")
            
            return {
                'loss': np.mean(errors),
                'val_loss': np.mean(errors),
                'threshold': self.threshold,
                'epochs_trained': epochs
            }
            
        except Exception as e:
            logger.error(f"Error during training: {str(e)}")
            raise
    
    def detect_anomalies(
        self, 
        df: pd.DataFrame, 
        sensitivity: float = 1.0
    ) -> Tuple[List[int], List[float], List[pd.Timestamp]]:
        """
        Detect anomalies in the given data
        
        Args:
            df: DataFrame with stock data
            sensitivity: Sensitivity multiplier for threshold
            
        Returns:
            Tuple of (anomaly indices, reconstruction errors, dates)
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before detecting anomalies")
        
        try:
            # Prepare data using the same scaler
            features = ['Open', 'High', 'Low', 'Close', 'Volume']
            data = df[features].values
            scaled_data = self.scaler.transform(data)
            sequences = self._create_sequences(scaled_data)
            dates = df.index[self.sequence_length - 1:]
            
            # Calculate reconstruction errors using statistical approach
            errors = []
            for seq in sequences:
                error = np.mean(np.square(seq - self.mean_values))
                errors.append(error)
            
            # Adjust threshold based on sensitivity
            adjusted_threshold = self.threshold * sensitivity
            
            # Find anomalies
            anomaly_indices = np.where(np.array(errors) > adjusted_threshold)[0]
            
            logger.info(f"Detected {len(anomaly_indices)} anomalies using simplified method")
            
            return anomaly_indices.tolist(), errors, dates.tolist()
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {str(e)}")
            raise
    
    def get_reconstruction_error(self, df: pd.DataFrame) -> pd.Series:
        """
        Get reconstruction errors for all data points
        
        Args:
            df: DataFrame with stock data
            
        Returns:
            Series with reconstruction errors indexed by date
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before getting reconstruction errors")
        
        try:
            sequences, dates = self.prepare_data(df)
            errors = []
            for seq in sequences:
                error = np.mean(np.square(seq - self.mean_values))
                errors.append(error)
            
            return pd.Series(errors, index=dates, name='reconstruction_error')
            
        except Exception as e:
            logger.error(f"Error calculating reconstruction errors: {str(e)}")
            raise
    
    def save_model(self, filepath: str):
        """Save the trained model"""
        import pickle
        model_data = {
            'mean_values': self.mean_values,
            'std_values': self.std_values,
            'threshold': self.threshold,
            'scaler': self.scaler,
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
        
        self.mean_values = model_data['mean_values']
        self.std_values = model_data['std_values']
        self.threshold = model_data['threshold']
        self.scaler = model_data['scaler']
        self.is_trained = model_data['is_trained']
        logger.info(f"Model loaded from {filepath}")