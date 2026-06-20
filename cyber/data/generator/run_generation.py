import csv
import random
import os
import json
from datetime import datetime, timedelta
from pathlib import Path

# Paths based on config
RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

def generate_data():
    print("[*] Generating synthetic SOC log data...")
    headers = ["timestamp", "source_ip", "user_id", "event_type", "status", "bytes_transferred", "geo_location", "device_id"]
    events = ["login", "file_access", "db_query", "api_call"]
    statuses = ["success", "failed", "denied"]
    
    logs = []
    now = datetime.now()
    
    for i in range(500):
        logs.append({
            "timestamp": (now - timedelta(minutes=random.randint(1, 1440))).isoformat(),
            "source_ip": f"192.168.1.{random.randint(1, 255)}",
            "user_id": f"USR-{random.randint(100, 150)}",
            "event_type": random.choice(events),
            "status": random.choice(statuses),
            "bytes_transferred": random.randint(100, 50000),
            "geo_location": random.choice(["US", "UK", "IN", "SG", "UNKNOWN"]),
            "device_id": f"DEV-{random.randint(10, 50)}"
        })

    # Write Raw Logs
    with open(RAW_DIR / "sample_logs.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(logs)

    # Seed an initial Critical Alert so the dashboard has immediate visual data (Phase 6 mock)
    mock_alerts = [{
        "id": "ALT-9999",
        "timestamp": now.isoformat(),
        "entity_id": "USR-142",
        "risk_score": 95.5,
        "severity": "Critical",
        "threat_type": "brute_force",
        "recommendation": ["Lock account", "Force password reset", "Block source IP"]
    }]
    
    with open(PROCESSED_DIR / "alerts.json", "w") as f:
        json.dump(mock_alerts, f)
        
    print("[+] Synthetic data generated successfully.")

if __name__ == "__main__":
    generate_data()