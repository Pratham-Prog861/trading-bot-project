import os
import logging
from logging.handlers import RotatingFileHandler

def setup_logging() -> None:
    """
    Configures the global logging system to output to logs/trading.log.
    Creates the logs directory if it does not exist.
    """
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_file = os.path.join(log_dir, "trading.log")

    # Set up root logger to log info level and above
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # Prevent duplicate handlers if setup is called multiple times
    if not root_logger.handlers:
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding="utf-8"
        )
        # Formatter format: YYYY-MM-DD HH:MM:SS - LEVEL - Message
        formatter = logging.Formatter(
            fmt="%(levelname)s - %(message)s"
        )
        # Note: If timestamps are desired in the prefix, we can configure:
        # "%(asctime)s - %(levelname)s - %(message)s" with datefmt="%Y-%m-%d %H:%M:%S"
        # The prompt examples specifically showed "INFO - Sending MARKET BUY..." and also mentioned "Use timestamps and log levels."
        # Let's combine them: we will use a standard format containing the timestamp, level, and message.
        # For exact compatibility with the example: we will use '%(asctime)s - %(levelname)s - %(message)s' 
        # or similar. Let's configure: '%(levelname)s - %(message)s' but prefix or format with timestamps.
        # Let's use:
        formatter = logging.Formatter(
            fmt="%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
        
        # Ensure third-party libraries don't flood the logs with details below warning
        logging.getLogger("binance").setLevel(logging.WARNING)
        logging.getLogger("urllib3").setLevel(logging.WARNING)
