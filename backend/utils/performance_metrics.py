"""
Performance metrics calculation utilities
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import time
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class PerformanceTracker:
    """Track and calculate performance metrics for the system"""
    
    def __init__(self):
        self.metrics = {}
        self.start_times = {}
    
    def start_timer(self, operation: str):
        """Start timing an operation"""
        self.start_times[operation] = time.time()
    
    def end_timer(self, operation: str) -> float:
        """End timing an operation and return duration"""
        if operation in self.start_times:
            duration = time.time() - self.start_times[operation]
            
            if operation not in self.metrics:
                self.metrics[operation] = []
            
            self.metrics[operation].append(duration)
            del self.start_times[operation]
            
            return duration
        return 0.0
    
    def get_stats(self, operation: str) -> Dict[str, float]:
        """Get statistics for an operation"""
        if operation not in self.metrics or not self.metrics[operation]:
            return {}
        
        times = self.metrics[operation]
        return {
            'count': len(times),
            'mean': np.mean(times),
            'median': np.median(times),
            'min': np.min(times),
            'max': np.max(times),
            'std': np.std(times),
            'total': np.sum(times)
        }
    
    def get_all_stats(self) -> Dict[str, Dict[str, float]]:
        """Get statistics for all operations"""
        return {op: self.get_stats(op) for op in self.metrics.keys()}

# Global performance tracker instance
performance_tracker = PerformanceTracker()

def calculate_prediction_accuracy(
    actual_prices: List[float],
    predicted_prices: List[float]
) -> Dict[str, float]:
    """
    Calculate prediction accuracy metrics
    
    Args:
        actual_prices: List of actual prices
        predicted_prices: List of predicted prices
        
    Returns:
        Dictionary with accuracy metrics
    """
    try:
        actual = np.array(actual_prices)
        predicted = np.array(predicted_prices)
        
        # Ensure same length
        min_len = min(len(actual), len(predicted))
        actual = actual[:min_len]
        predicted = predicted[:min_len]
        
        if len(actual) == 0:
            return {'error': 'No data points to compare'}
        
        # Mean Absolute Error
        mae = np.mean(np.abs(actual - predicted))
        
        # Mean Squared Error
        mse = np.mean((actual - predicted) ** 2)
        
        # Root Mean Squared Error
        rmse = np.sqrt(mse)
        
        # Mean Absolute Percentage Error
        mape = np.mean(np.abs((actual - predicted) / actual)) * 100
        
        # R-squared
        ss_res = np.sum((actual - predicted) ** 2)
        ss_tot = np.sum((actual - np.mean(actual)) ** 2)
        r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
        
        # Directional Accuracy
        if len(actual) > 1:
            actual_direction = np.diff(actual) > 0
            predicted_direction = np.diff(predicted) > 0
            directional_accuracy = np.mean(actual_direction == predicted_direction) * 100
        else:
            directional_accuracy = 0
        
        return {
            'mae': float(mae),
            'mse': float(mse),
            'rmse': float(rmse),
            'mape': float(mape),
            'r2': float(r2),
            'directional_accuracy': float(directional_accuracy),
            'data_points': len(actual)
        }
        
    except Exception as e:
        logger.error(f"Error calculating prediction accuracy: {str(e)}")
        return {'error': str(e)}

def calculate_anomaly_detection_metrics(
    true_anomalies: List[int],
    detected_anomalies: List[int],
    total_points: int
) -> Dict[str, float]:
    """
    Calculate anomaly detection performance metrics
    
    Args:
        true_anomalies: List of true anomaly indices
        detected_anomalies: List of detected anomaly indices
        total_points: Total number of data points
        
    Returns:
        Dictionary with detection metrics
    """
    try:
        true_set = set(true_anomalies)
        detected_set = set(detected_anomalies)
        
        # True Positives, False Positives, False Negatives
        tp = len(true_set.intersection(detected_set))
        fp = len(detected_set - true_set)
        fn = len(true_set - detected_set)
        tn = total_points - tp - fp - fn
        
        # Precision, Recall, F1-Score
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        # Accuracy
        accuracy = (tp + tn) / total_points if total_points > 0 else 0
        
        return {
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1_score),
            'accuracy': float(accuracy),
            'true_positives': tp,
            'false_positives': fp,
            'false_negatives': fn,
            'true_negatives': tn
        }
        
    except Exception as e:
        logger.error(f"Error calculating anomaly detection metrics: {str(e)}")
        return {'error': str(e)}

def calculate_system_performance_metrics() -> Dict[str, any]:
    """
    Calculate overall system performance metrics
    
    Returns:
        Dictionary with system performance data
    """
    try:
        import psutil
        import os
        
        # CPU and Memory usage
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        
        # Disk usage
        disk = psutil.disk_usage('/')
        
        # Process information
        process = psutil.Process(os.getpid())
        process_memory = process.memory_info()
        
        # Performance tracker stats
        operation_stats = performance_tracker.get_all_stats()
        
        return {
            'system_metrics': {
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'memory_available_gb': memory.available / (1024**3),
                'disk_percent': (disk.used / disk.total) * 100,
                'disk_free_gb': disk.free / (1024**3)
            },
            'process_metrics': {
                'memory_rss_mb': process_memory.rss / (1024**2),
                'memory_vms_mb': process_memory.vms / (1024**2),
                'cpu_percent': process.cpu_percent(),
                'num_threads': process.num_threads()
            },
            'operation_stats': operation_stats,
            'timestamp': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error calculating system performance: {str(e)}")
        return {'error': str(e)}

def benchmark_operation(func, *args, **kwargs):
    """
    Benchmark a function execution
    
    Args:
        func: Function to benchmark
        *args: Function arguments
        **kwargs: Function keyword arguments
        
    Returns:
        Tuple of (result, execution_time)
    """
    start_time = time.time()
    try:
        result = func(*args, **kwargs)
        execution_time = time.time() - start_time
        return result, execution_time
    except Exception as e:
        execution_time = time.time() - start_time
        logger.error(f"Error in benchmarked operation: {str(e)}")
        return None, execution_time

def calculate_model_performance_summary(
    prediction_metrics: Dict[str, float],
    anomaly_metrics: Dict[str, float],
    execution_times: Dict[str, float]
) -> Dict[str, any]:
    """
    Calculate comprehensive model performance summary
    
    Args:
        prediction_metrics: Prediction accuracy metrics
        anomaly_metrics: Anomaly detection metrics
        execution_times: Execution time metrics
        
    Returns:
        Dictionary with performance summary
    """
    try:
        # Overall performance score (0-100)
        prediction_score = 0
        if 'mape' in prediction_metrics and prediction_metrics['mape'] > 0:
            prediction_score = max(0, 100 - prediction_metrics['mape'])
        
        anomaly_score = 0
        if 'f1_score' in anomaly_metrics:
            anomaly_score = anomaly_metrics['f1_score'] * 100
        
        # Speed score (based on execution times)
        speed_score = 100  # Default high score
        if execution_times:
            avg_time = np.mean(list(execution_times.values()))
            # Penalize if average operation takes more than 5 seconds
            if avg_time > 5:
                speed_score = max(0, 100 - (avg_time - 5) * 10)
        
        overall_score = (prediction_score * 0.4 + anomaly_score * 0.4 + speed_score * 0.2)
        
        return {
            'overall_score': float(overall_score),
            'prediction_score': float(prediction_score),
            'anomaly_score': float(anomaly_score),
            'speed_score': float(speed_score),
            'detailed_metrics': {
                'prediction': prediction_metrics,
                'anomaly_detection': anomaly_metrics,
                'execution_times': execution_times
            },
            'performance_grade': _get_performance_grade(overall_score),
            'recommendations': _get_performance_recommendations(
                prediction_score, anomaly_score, speed_score
            )
        }
        
    except Exception as e:
        logger.error(f"Error calculating performance summary: {str(e)}")
        return {'error': str(e)}

def _get_performance_grade(score: float) -> str:
    """Get performance grade based on score"""
    if score >= 90:
        return 'A+'
    elif score >= 80:
        return 'A'
    elif score >= 70:
        return 'B'
    elif score >= 60:
        return 'C'
    else:
        return 'D'

def _get_performance_recommendations(
    prediction_score: float,
    anomaly_score: float,
    speed_score: float
) -> List[str]:
    """Get performance improvement recommendations"""
    recommendations = []
    
    if prediction_score < 70:
        recommendations.append("Consider tuning prediction model parameters or using more training data")
    
    if anomaly_score < 70:
        recommendations.append("Adjust anomaly detection sensitivity or combine multiple detection methods")
    
    if speed_score < 70:
        recommendations.append("Optimize model inference speed or consider model compression techniques")
    
    if not recommendations:
        recommendations.append("System performance is good. Consider monitoring for consistency.")
    
    return recommendations