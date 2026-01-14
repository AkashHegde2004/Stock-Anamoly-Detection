"""
Hybrid Anomaly Detection Service
Combines multiple detection methods for robust anomaly identification
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import logging

from models.lstm_autoencoder import LSTMAutoencoder
from models.isolation_forest import IsolationForestDetector
from schemas.stock_schemas import Anomaly, AnomalyType

logger = logging.getLogger(__name__)

class HybridAnomalyDetector:
    """
    Hybrid anomaly detection system combining:
    1. LSTM Autoencoder (Deep Learning)
    2. Isolation Forest (Classical ML)
    3. Statistical Methods
    
    Uses weighted fusion for improved robustness and academic value
    """
    
    def __init__(
        self,
        lstm_weight: float = 0.4,
        isolation_weight: float = 0.3,
        statistical_weight: float = 0.3
    ):
        """
        Initialize hybrid detector
        
        Args:
            lstm_weight: Weight for LSTM autoencoder results
            isolation_weight: Weight for isolation forest results
            statistical_weight: Weight for statistical methods
        """
        self.lstm_weight = lstm_weight
        self.isolation_weight = isolation_weight
        self.statistical_weight = statistical_weight
        
        # Ensure weights sum to 1
        total_weight = lstm_weight + isolation_weight + statistical_weight
        self.lstm_weight /= total_weight
        self.isolation_weight /= total_weight
        self.statistical_weight /= total_weight
        
        # Initialize individual detectors
        self.lstm_detector = LSTMAutoencoder()
        self.isolation_detector = IsolationForestDetector()
        
        self.is_trained = False
    
    def train(self, df: pd.DataFrame, **kwargs) -> Dict:
        """
        Train all detection models
        
        Args:
            df: Training data DataFrame
            **kwargs: Additional parameters for individual models
            
        Returns:
            Dictionary with training results
        """
        try:
            logger.info("Training hybrid anomaly detection system...")
            
            results = {}
            
            # Train LSTM Autoencoder
            logger.info("Training LSTM Autoencoder...")
            lstm_results = self.lstm_detector.train(
                df, 
                epochs=kwargs.get('lstm_epochs', 50),
                batch_size=kwargs.get('lstm_batch_size', 32)
            )
            results['lstm'] = lstm_results
            
            # Train Isolation Forest
            logger.info("Training Isolation Forest...")
            isolation_results = self.isolation_detector.fit(df)
            results['isolation_forest'] = isolation_results
            
            self.is_trained = True
            
            logger.info("Hybrid anomaly detection system training completed")
            return results
            
        except Exception as e:
            logger.error(f"Error training hybrid detector: {str(e)}")
            raise
    
    def detect_anomalies(
        self, 
        df: pd.DataFrame, 
        sensitivity: float = 0.05,
        methods: List[str] = None
    ) -> List[Anomaly]:
        """
        Detect anomalies using hybrid approach
        
        Args:
            df: DataFrame with stock data
            sensitivity: Detection sensitivity (0.01 to 0.1)
            methods: List of methods to use (default: all)
            
        Returns:
            List of detected anomalies
        """
        if not self.is_trained:
            raise ValueError("Models must be trained before detecting anomalies")
        
        if methods is None:
            methods = ["lstm_autoencoder", "isolation_forest", "statistical"]
        
        try:
            logger.info(f"Detecting anomalies using methods: {methods}")
            
            # Get results from each method
            method_results = {}
            
            if "lstm_autoencoder" in methods:
                lstm_indices, lstm_scores, lstm_dates = self.lstm_detector.detect_anomalies(
                    df, sensitivity=sensitivity * 2  # Adjust sensitivity for LSTM
                )
                method_results['lstm'] = {
                    'indices': lstm_indices,
                    'scores': lstm_scores,
                    'dates': lstm_dates
                }
            
            if "isolation_forest" in methods:
                iso_indices, iso_scores, iso_dates = self.isolation_detector.detect_anomalies(df)
                method_results['isolation'] = {
                    'indices': iso_indices,
                    'scores': iso_scores,
                    'dates': iso_dates
                }
            
            if "statistical" in methods:
                stat_anomalies = self._detect_statistical_anomalies(df, sensitivity)
                method_results['statistical'] = stat_anomalies
            
            # Fuse results using weighted approach
            fused_anomalies = self._fuse_anomaly_results(df, method_results, sensitivity)
            
            # Categorize and enrich anomalies
            categorized_anomalies = self._categorize_anomalies(df, fused_anomalies)
            
            logger.info(f"Detected {len(categorized_anomalies)} anomalies using hybrid approach")
            return categorized_anomalies
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {str(e)}")
            raise
    
    def _detect_statistical_anomalies(
        self, 
        df: pd.DataFrame, 
        sensitivity: float
    ) -> Dict:
        """
        Detect anomalies using statistical methods
        
        Args:
            df: DataFrame with stock data
            sensitivity: Detection sensitivity
            
        Returns:
            Dictionary with statistical anomaly results
        """
        anomaly_indices = []
        anomaly_scores = []
        anomaly_types = []
        
        try:
            # 1. Price volatility spikes
            returns = df['Close'].pct_change()
            volatility = returns.rolling(20).std()
            vol_threshold = volatility.quantile(1 - sensitivity)
            
            vol_anomalies = np.where(volatility > vol_threshold)[0]
            anomaly_indices.extend(vol_anomalies)
            anomaly_scores.extend([volatility.iloc[i] / vol_threshold for i in vol_anomalies])
            anomaly_types.extend(['high_volatility'] * len(vol_anomalies))
            
            # 2. Volume shocks
            volume_change = df['Volume'].pct_change()
            volume_threshold = volume_change.quantile(1 - sensitivity)
            volume_low_threshold = volume_change.quantile(sensitivity)
            
            vol_shock_high = np.where(volume_change > volume_threshold)[0]
            vol_shock_low = np.where(volume_change < volume_low_threshold)[0]
            
            anomaly_indices.extend(vol_shock_high)
            anomaly_indices.extend(vol_shock_low)
            anomaly_scores.extend([abs(volume_change.iloc[i]) / volume_threshold for i in vol_shock_high])
            anomaly_scores.extend([abs(volume_change.iloc[i]) / abs(volume_low_threshold) for i in vol_shock_low])
            anomaly_types.extend(['volume_shock'] * (len(vol_shock_high) + len(vol_shock_low)))
            
            # 3. Price gaps
            price_gaps = ((df['Open'] - df['Close'].shift(1)) / df['Close'].shift(1)).abs()
            gap_threshold = price_gaps.quantile(1 - sensitivity)
            
            gap_anomalies = np.where(price_gaps > gap_threshold)[0]
            anomaly_indices.extend(gap_anomalies)
            anomaly_scores.extend([price_gaps.iloc[i] / gap_threshold for i in gap_anomalies])
            
            # Determine gap type (spike or crash)
            for i in gap_anomalies:
                if i > 0:
                    gap_direction = df['Open'].iloc[i] - df['Close'].iloc[i-1]
                    if gap_direction > 0:
                        anomaly_types.append('price_spike')
                    else:
                        anomaly_types.append('price_crash')
                else:
                    anomaly_types.append('price_spike')  # Default for first data point
            
            return {
                'indices': anomaly_indices,
                'scores': anomaly_scores,
                'types': anomaly_types,
                'dates': df.index.tolist()
            }
            
        except Exception as e:
            logger.error(f"Error in statistical anomaly detection: {str(e)}")
            return {'indices': [], 'scores': [], 'types': [], 'dates': []}
    
    def _fuse_anomaly_results(
        self, 
        df: pd.DataFrame, 
        method_results: Dict, 
        sensitivity: float
    ) -> List[Dict]:
        """
        Fuse results from multiple detection methods
        
        Args:
            df: DataFrame with stock data
            method_results: Results from individual methods
            sensitivity: Detection sensitivity
            
        Returns:
            List of fused anomaly results
        """
        # Create a score matrix for all data points
        n_points = len(df)
        combined_scores = np.zeros(n_points)
        
        # Add weighted scores from each method
        if 'lstm' in method_results:
            lstm_data = method_results['lstm']
            for i, score in enumerate(lstm_data['scores']):
                if i < n_points:
                    combined_scores[i] += self.lstm_weight * score
        
        if 'isolation' in method_results:
            iso_data = method_results['isolation']
            for i, score in enumerate(iso_data['scores']):
                if i < n_points:
                    combined_scores[i] += self.isolation_weight * score
        
        if 'statistical' in method_results:
            stat_data = method_results['statistical']
            for i, idx in enumerate(stat_data['indices']):
                if idx < n_points and i < len(stat_data['scores']):
                    combined_scores[idx] += self.statistical_weight * stat_data['scores'][i]
        
        # Determine threshold for combined scores
        threshold = np.percentile(combined_scores, (1 - sensitivity) * 100)
        
        # Find anomalies above threshold
        anomaly_indices = np.where(combined_scores > threshold)[0]
        
        fused_anomalies = []
        for idx in anomaly_indices:
            fused_anomalies.append({
                'index': int(idx),
                'date': df.index[idx],
                'score': float(combined_scores[idx]),
                'confidence': min(float(combined_scores[idx] / threshold), 1.0)
            })
        
        return fused_anomalies
    
    def _categorize_anomalies(
        self, 
        df: pd.DataFrame, 
        anomalies: List[Dict]
    ) -> List[Anomaly]:
        """
        Categorize detected anomalies into specific types
        
        Args:
            df: DataFrame with stock data
            anomalies: List of detected anomalies
            
        Returns:
            List of categorized Anomaly objects
        """
        categorized = []
        
        for anomaly in anomalies:
            idx = anomaly['index']
            date = anomaly['date']
            score = anomaly['score']
            confidence = anomaly['confidence']
            
            # Analyze the anomaly to determine its type
            anomaly_type, supporting_indicators, description = self._analyze_anomaly_type(df, idx)
            
            categorized_anomaly = Anomaly(
                date=date,
                anomaly_type=anomaly_type,
                severity_score=min(score, 1.0),
                confidence=confidence,
                supporting_indicators=supporting_indicators,
                description=description
            )
            
            categorized.append(categorized_anomaly)
        
        return categorized
    
    def _analyze_anomaly_type(
        self, 
        df: pd.DataFrame, 
        idx: int
    ) -> Tuple[AnomalyType, Dict[str, float], str]:
        """
        Analyze an anomaly to determine its type and characteristics
        
        Args:
            df: DataFrame with stock data
            idx: Index of the anomaly
            
        Returns:
            Tuple of (anomaly_type, supporting_indicators, description)
        """
        try:
            # Get current and previous data points
            current = df.iloc[idx]
            previous = df.iloc[idx-1] if idx > 0 else current
            
            # Calculate key metrics
            price_change = (current['Close'] - previous['Close']) / previous['Close']
            volume_change = (current['Volume'] - previous['Volume']) / previous['Volume'] if previous['Volume'] > 0 else 0
            
            # Calculate volatility
            if idx >= 5:
                recent_returns = df['Close'].iloc[idx-4:idx+1].pct_change().dropna()
                volatility = recent_returns.std()
            else:
                volatility = 0
            
            # Determine anomaly type based on characteristics
            supporting_indicators = {
                'price_change_pct': float(price_change * 100),
                'volume_change_pct': float(volume_change * 100),
                'volatility': float(volatility),
                'high_low_range_pct': float((current['High'] - current['Low']) / current['Close'] * 100)
            }
            
            # Classification logic
            if abs(price_change) > 0.05:  # 5% price change
                if price_change > 0:
                    anomaly_type = AnomalyType.PRICE_SPIKE
                    description = f"Sudden price spike of {price_change*100:.2f}%"
                else:
                    anomaly_type = AnomalyType.PRICE_CRASH
                    description = f"Sudden price crash of {abs(price_change)*100:.2f}%"
            elif abs(volume_change) > 2.0:  # 200% volume change
                anomaly_type = AnomalyType.VOLUME_SHOCK
                description = f"Volume shock with {volume_change*100:.1f}% change"
            elif volatility > 0.03:  # High volatility
                anomaly_type = AnomalyType.HIGH_VOLATILITY
                description = f"High volatility period detected"
            else:
                # Check for trend breaks using simple moving averages
                if idx >= 20:
                    sma_short = df['Close'].iloc[idx-4:idx+1].mean()
                    sma_long = df['Close'].iloc[idx-19:idx+1].mean()
                    
                    if sma_short > sma_long * 1.02:
                        anomaly_type = AnomalyType.TREND_BREAKOUT
                        description = "Potential trend breakout detected"
                    elif sma_short < sma_long * 0.98:
                        anomaly_type = AnomalyType.TREND_BREAKDOWN
                        description = "Potential trend breakdown detected"
                    else:
                        anomaly_type = AnomalyType.HIGH_VOLATILITY
                        description = "Market anomaly detected"
                else:
                    anomaly_type = AnomalyType.HIGH_VOLATILITY
                    description = "Market anomaly detected"
            
            return anomaly_type, supporting_indicators, description
            
        except Exception as e:
            logger.error(f"Error analyzing anomaly type: {str(e)}")
            return (
                AnomalyType.HIGH_VOLATILITY,
                {'error': str(e)},
                "Anomaly detected (analysis failed)"
            )
    
    def get_detection_summary(self, anomalies: List[Anomaly]) -> Dict[str, int]:
        """
        Generate summary statistics for detected anomalies
        
        Args:
            anomalies: List of detected anomalies
            
        Returns:
            Dictionary with summary statistics
        """
        summary = {
            'total_anomalies': len(anomalies),
            'price_spikes': 0,
            'price_crashes': 0,
            'high_volatility': 0,
            'volume_shocks': 0,
            'trend_breakouts': 0,
            'trend_breakdowns': 0
        }
        
        for anomaly in anomalies:
            if anomaly.anomaly_type == AnomalyType.PRICE_SPIKE:
                summary['price_spikes'] += 1
            elif anomaly.anomaly_type == AnomalyType.PRICE_CRASH:
                summary['price_crashes'] += 1
            elif anomaly.anomaly_type == AnomalyType.HIGH_VOLATILITY:
                summary['high_volatility'] += 1
            elif anomaly.anomaly_type == AnomalyType.VOLUME_SHOCK:
                summary['volume_shocks'] += 1
            elif anomaly.anomaly_type == AnomalyType.TREND_BREAKOUT:
                summary['trend_breakouts'] += 1
            elif anomaly.anomaly_type == AnomalyType.TREND_BREAKDOWN:
                summary['trend_breakdowns'] += 1
        
        return summary