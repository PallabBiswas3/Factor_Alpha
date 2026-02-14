import os
from datetime import datetime

from src.utils.logger import setup_logging

# --- Project Paths ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
CACHE_DIR = os.path.join(BASE_DIR, "cache")  # New cache directory
os.makedirs(LOGS_DIR, exist_ok=True)  # Ensure logs directory exists
os.makedirs(CACHE_DIR, exist_ok=True)  # Ensure cache directory exists

# --- Data Configuration ---
UNIVERSE = "sp500.csv"  # example
START = "2016-01-01"
END = "2020-12-31"

# --- Logging Configuration ---
LOG_FILE_PATH = os.path.join(
    LOGS_DIR, f"app_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
)
LOGGER = setup_logging(
    log_file=LOG_FILE_PATH,
    log_level="DEBUG",  # Can be set to DEBUG, INFO, WARNING, ERROR, CRITICAL
    console_logging=True,
    file_logging=True,
)
