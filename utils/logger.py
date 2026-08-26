# ─────────────────────────────────────────────
# hey-gemma / utils/logger.py
# Merkezi logger kurulumu ve yapılandırması
# ─────────────────────────────────────────────

import logging
import os
from pathlib import Path

def setup_logger(level: str = "INFO") -> None:
    """
    Root logger'ı yapılandırır.
    Hem console (StreamHandler) hem de file (FileHandler) için çalışır.
    """
    # Create logs directory if it doesn't exist
    log_dir = Path("logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = log_dir / "app.log"
    
    # Define format
    formatter = logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")
    
    # Configure root logger
    root_logger = logging.getLogger()
    
    # Set numeric log level based on string input
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    root_logger.setLevel(numeric_level)
    
    # Clear any existing handlers to prevent duplicates
    if root_logger.hasHandlers():
        root_logger.handlers.clear()
        
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # File handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)
