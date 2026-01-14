"""
Isolation Forest for Multivariate Anomaly Detection
Classical ML approach for detecting anomalies in stock market data
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from typing import List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class IsolationForestDetector:
    """
    Isolation Forest anomaly detector for multivariate stock data
    
    Uses ensemble of isolation trees to identify anomalous patterns
    in multiple features simultaneously
    """
    
    def __init__(
        self,
        contamination: float = 0.05,
        n_estimators: int = 100,
        random_state: int = 42
    ):
        """
        Initialize Isolation Forest detector
        
        Args:
            contamination: Expected proportion of anomalies
            n_estimators: Number of trees in the ensemble
            random_state: Random seed for reproducibility
        """
        self.contamination = contamination
        self.n_estimators = n_estimators
        self.random_state = random_state
        
        self.model = IsolationForest(
            contamination=contamination,
            n_estimators=n_estimators,
            random_state=random_state,
            n_jobs=-1
        )
        
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.feature_names = []
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare features for anomaly detection
        
        Args:
            df: DataFrame with stock data and technical indicators
            
        Returns:
            DataFrame with prepared features
        """
        try:
            features = df.copy()
            
            # Basic OHLCV features
            base_features = ['Open', 'High', 'Low', 'Close', 'Volume']
            
            # Price-based derived features
            features['price_range'] = (features['High'] - features['Low']) / features['Close']
            features['price_change'] = features['Close'].pct_change()
            features['volume_change'] = features['Volume'].pct_change()
            
            # Volatility features
            features['volatility_5d'] = features['Close'].rolling(5).std()
            features['volatility_20d'] = features['Close'].rolling(20).std()
            
            # Volume features
            features['volume_ma_ratio'] = features['Volume'] / features['Volume'].rolling(20).mean()
            
            # Price position features
            features['high_low_ratio'] = features['High'] / features['Low']
            features['close_position'] = (features['Close'] - features['Low']) / (features['High'] - features['Low'])
            
            # Technical indicator features (if available)
            technical_features = []
            if 'rsi' in df.columns:
                technical_features.append('rsi')
            if 'macd_line' in df.columns:
                technical_features.append('macd_line')
            if 'bb_upper' in df.columns and 'bb_lower' in df.columns:
                features['bb_position'] = (features['Close'] - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'])
                technical_features.append('bb_position')
            
            # Select final feature set
            selected_features = base_features + [
                'price_range', 'price_change', 'volume_change',
                'volatility_5d', 'volatility_20d', 'volume_ma_ratio',
                'high_low_ratio', 'close_position'
            ] + technical_features
            
            # Filter existing columns
            available_features = [f for f in selected_features if f in features.columns]
            self.feature_names = available_features
            
            result = features[available_features].copy()
            
            # Handle infinite and NaN values
            result = result.replace([np.inf, -np.inf], np.nan)
            result = result.ffill().bfill()
            
            logger.info(f"Prepared {len(available_features)} features for Isolation Forest")
            return result
            
        except Exception as e:
            logger.error(f"Error preparing features: {str(e)}")
            raise
    
    def fit(self, df: pd.DataFrame) -> dict:
        """
        Fit the Isolation Forest model
        
        Args:
            df: Training data DataFrame
            
        Returns:
            Dictionary with fitting information
        """
        try:
            logger.info("Fitting Isolation Forest model...")
            
            # Prepare features
            features = self.prepare_features(df)
            
            # Scale features
            scaled_features = self.scaler.fit_transform(features)
            
            # Fit the model
            self.model.fit(scaled_features)
            
            self.is_fitted = True
            
            # Get anomaly scores for training data
            anomaly_scores = self.model.decision_function(scaled_features)
            predictions = self.model.predict(scaled_features)
            
            n_anomalies = np.sum(predictions == -1)
            
            logger.info(f"Isolation Forest fitted. Detected {n_anomalies} anomalies in training data")
            
            return {
                'n_features': len(self.feature_names),
                'n_samples': len(features),
                'n_anomalies_training': n_anomalies,
                'contamination': self.contamination,
                'feature_names': self.feature_names
            }
            
        except Exception as e:
            logger.error(f"Error fitting Isolation Forest: {str(e)}")
            raise
    
    def detect_anomalies(
        self, 
        df: pd.DataFrame
    ) -> Tuple[List[int], List[float], List[pd.Timestamp]]:
        """
        Detect anomalies in the given data
        
        Args:
            df: DataFrame with stock data
            
        Returns:
            Tuple of (anomaly indices, anomaly scores, dates)
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before detecting anomalies")
        
        try:
            # Prepare features
            features = self.prepare_features(df)
            
            # Scale features
            scaled_features = self.scaler.transform(features)
            
            # Get predictions and scores
            predictions = self.model.predict(scaled_features)
            anomaly_scores = self.model.decision_function(scaled_features)
            
            # Find anomaly indices
            anomaly_indices = np.where(predictions == -1)[0]
            
            # Convert scores to positive values (lower score = more anomalous)
            normalized_scores = 1 / (1 + np.exp(anomaly_scores))  # Sigmoid transformation
            
            logger.info(f"Detected {len(anomaly_indices)} anomalies using Isolation Forest")
            
            return (
                anomaly_indices.tolist(),
                normalized_scores.tolist(),
                df.index.tolist()
            )
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {str(e)}")
            raise
    
    def get_feature_importance(self, df: pd.DataFrame) -> pd.Series:
        """
        Calculate feature importance based on anomaly contribution
        
        Args:
            df: DataFrame with stock data
            
        Returns:
            Series with feature importance scores
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before calculating feature importance")
        
        try:
            features = self.prepare_features(df)
            scaled_features = self.scaler.transform(features)
            
            # Calculate anomaly scores
            base_scores = self.model.decision_function(scaled_features)
            
            # Calculate importance by feature perturbation
            importance_scores = []
            
            for i, feature_name in enumerate(self.feature_names):
                # Create perturbed data (set feature to mean)
                perturbed_features = scaled_features.copy()
                perturbed_features[:, i] = 0  # Mean after scaling
                
                # Calculate new scores
                perturbed_scores = self.model.decision_function(perturbed_features)
                
                # Importance is the change in anomaly detection
                importance = np.mean(np.abs(base_scores - perturbed_scores))
                importance_scores.append(importance)
            
            return pd.Series(importance_scores, index=self.feature_names, name='importance')
            
        except Exception as e:
            logger.error(f"Error calculating feature importance: {str(e)}")
            return pd.Series([], name='importance')
    
    def get_anomaly_explanation(
        self, 
        df: pd.DataFrame, 
        anomaly_index: int
    ) -> dict:
        """
        Explain why a specific data point was flagged as anomalous
        
        Args:
            df: DataFrame with stock data
            anomaly_index: Index of the anomalous data point
            
        Returns:
            Dictionary with explanation details
        """
        try:
            features = self.prepare_features(df)
            
            if anomaly_index >= len(features):
                return {'error': 'Invalid anomaly index'}
            
            # Get the anomalous data point
            anomaly_point = features.iloc[anomaly_index]
            
            # Calculate feature deviations from normal ranges
            feature_stats = features.describe()
            
            explanations = {}
            for feature in self.feature_names:
                value = anomaly_point[feature]
                mean = feature_stats.loc['mean', feature]
                std = feature_stats.loc['std', feature]
                
                # Calculate z-score
                z_score = (value - mean) / std if std > 0 else 0
                
                explanations[feature] = {
                    'value': float(value),
                    'mean': float(mean),
                    'std': float(std),
                    'z_score': float(z_score),
                    'deviation_level': self._classify_deviation(abs(z_score))
                }
            
            return {
                'date': df.index[anomaly_index],
                'feature_explanations': explanations,
                'most_anomalous_features': self._get_top_anomalous_features(explanations, top_k=3)
            }
            
        except Exception as e:
            logger.error(f"Error explaining anomaly: {str(e)}")
            return {'error': str(e)}
    
    def _classify_deviation(self, z_score: float) -> str:
        """Classify the level of deviation based on z-score"""
        if z_score > 3:
            return 'Extreme'
        elif z_score > 2:
            return 'High'
        elif z_score > 1:
            return 'Moderate'
        else:
            return 'Normal'
    
    def _get_top_anomalous_features(self, explanations: dict, top_k: int = 3) -> list:
        """Get the top k most anomalous features"""
        feature_scores = [(feature, abs(data['z_score'])) 
                         for feature, data in explanations.items()]
        feature_scores.sort(key=lambda x: x[1], reverse=True)
        return [feature for feature, score in feature_scores[:top_k]]