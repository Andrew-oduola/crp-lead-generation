import logging
import sys
from pathlib import Path
from datetime import datetime

def setup_logger():
    """Setup logging configuration"""
    
    # Create logs directory
    log_dir = Path(__file__).parent.parent.parent / 'logs'
    log_dir.mkdir(exist_ok=True)
    
    # Log filename with timestamp
    log_file = log_dir / f"scraper_{datetime.now().strftime('%Y_%m_%d')}.log"
    
    # Configure logging
    logger = logging.getLogger('lead_gen_bot')
    logger.setLevel(logging.INFO)
    
    # File handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    
    # Console handler with UTF-8 encoding for Windows
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    # FOR WINDOWS: Simple formatter without emojis
    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Set console encoding to UTF-8 (Windows fix)
    if sys.platform == 'win32':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger