"""
Logging configuration for the stock analysis system
"""

import logging
import logging.handlers
import os
from datetime import datetime
from typing import Optional

def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    max_file_size: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5
) -> logging.Logger:
    """
    Setup comprehensive logging configuration
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file (optional)
        max_file_size: Maximum log file size in bytes
        backup_count: Number of backup log files to keep
        
    Returns:
        Configured logger instance
    """
    
    # Create logs directory if it doesn't exist
    if log_file:
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
    
    # Configure root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level.upper()))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (if log_file is specified)
    if log_file:
        file_handler = logging.handlers.RotatingFileHandler(
            filename=log_file,
            maxBytes=max_file_size,
            backupCount=backup_count
        )
        file_handler.setLevel(getattr(logging, log_level.upper()))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    # Suppress some noisy loggers
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)
    logging.getLogger('tensorflow').setLevel(logging.ERROR)
    
    logger.info(f"Logging configured with level: {log_level}")
    if log_file:
        logger.info(f"Log file: {log_file}")
    
    return logger

def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a specific module
    
    Args:
        name: Logger name (usually __name__)
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)

class PerformanceLogger:
    """Logger for performance metrics and timing"""
    
    def __init__(self, logger_name: str = "performance"):
        self.logger = logging.getLogger(logger_name)
        self.start_times = {}
    
    def start_operation(self, operation: str):
        """Start timing an operation"""
        self.start_times[operation] = datetime.now()
        self.logger.info(f"Started operation: {operation}")
    
    def end_operation(self, operation: str, additional_info: str = ""):
        """End timing an operation"""
        if operation in self.start_times:
            duration = datetime.now() - self.start_times[operation]
            duration_ms = duration.total_seconds() * 1000
            
            self.logger.info(
                f"Completed operation: {operation} "
                f"(Duration: {duration_ms:.2f}ms) {additional_info}"
            )
            
            del self.start_times[operation]
            return duration_ms
        else:
            self.logger.warning(f"Operation {operation} was not started")
            return 0
    
    def log_metric(self, metric_name: str, value: float, unit: str = ""):
        """Log a performance metric"""
        self.logger.info(f"Metric - {metric_name}: {value} {unit}")
    
    def log_error(self, operation: str, error: Exception):
        """Log an error during an operation"""
        self.logger.error(f"Error in operation {operation}: {str(error)}", exc_info=True)

# Global performance logger instance
perf_logger = PerformanceLogger()

def log_api_request(endpoint: str, method: str, status_code: int, duration_ms: float):
    """
    Log API request information
    
    Args:
        endpoint: API endpoint
        method: HTTP method
        status_code: Response status code
        duration_ms: Request duration in milliseconds
    """
    api_logger = logging.getLogger("api")
    
    log_level = logging.INFO
    if status_code >= 400:
        log_level = logging.ERROR
    elif status_code >= 300:
        log_level = logging.WARNING
    
    api_logger.log(
        log_level,
        f"{method} {endpoint} - {status_code} - {duration_ms:.2f}ms"
    )

def log_model_training(
    model_name: str,
    training_time: float,
    final_loss: float,
    validation_loss: float,
    epochs: int
):
    """
    Log model training information
    
    Args:
        model_name: Name of the model
        training_time: Training time in seconds
        final_loss: Final training loss
        validation_loss: Final validation loss
        epochs: Number of epochs trained
    """
    model_logger = logging.getLogger("model_training")
    
    model_logger.info(
        f"Model: {model_name} | "
        f"Training Time: {training_time:.2f}s | "
        f"Epochs: {epochs} | "
        f"Final Loss: {final_loss:.6f} | "
        f"Val Loss: {validation_loss:.6f}"
    )

def log_anomaly_detection(
    ticker: str,
    method: str,
    anomalies_detected: int,
    total_points: int,
    detection_time: float
):
    """
    Log anomaly detection results
    
    Args:
        ticker: Stock ticker
        method: Detection method used
        anomalies_detected: Number of anomalies detected
        total_points: Total data points analyzed
        detection_time: Detection time in seconds
    """
    anomaly_logger = logging.getLogger("anomaly_detection")
    
    anomaly_rate = (anomalies_detected / total_points * 100) if total_points > 0 else 0
    
    anomaly_logger.info(
        f"Ticker: {ticker} | "
        f"Method: {method} | "
        f"Anomalies: {anomalies_detected}/{total_points} ({anomaly_rate:.2f}%) | "
        f"Time: {detection_time:.2f}s"
    )

def log_prediction_results(
    ticker: str,
    horizon: int,
    model_type: str,
    accuracy_metrics: dict,
    prediction_time: float
):
    """
    Log prediction results
    
    Args:
        ticker: Stock ticker
        horizon: Prediction horizon in days
        model_type: Type of prediction model
        accuracy_metrics: Dictionary with accuracy metrics
        prediction_time: Prediction time in seconds
    """
    prediction_logger = logging.getLogger("prediction")
    
    mape = accuracy_metrics.get('mape', 0)
    r2 = accuracy_metrics.get('r2', 0)
    
    prediction_logger.info(
        f"Ticker: {ticker} | "
        f"Horizon: {horizon}d | "
        f"Model: {model_type} | "
        f"MAPE: {mape:.2f}% | "
        f"R²: {r2:.4f} | "
        f"Time: {prediction_time:.2f}s"
    )