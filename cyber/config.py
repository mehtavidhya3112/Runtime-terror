import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_RAW = BASE_DIR / "data" / "raw"
DATA_PROCESSED = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"

# Database config
DB_URL = 'sqlite:///./threat.db'

# Risk Scoring Config
RISK_THRESHOLDS = {
    'low': 25,
    'medium': 50,
    'high': 75,
    'critical': 90
}

# Ensure directories exist on startup
DATA_RAW.mkdir(parents=True, exist_ok=True)
DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)