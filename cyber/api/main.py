from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import os
from datetime import datetime

app = FastAPI(title="Cyber Threat Monitoring API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALERTS_FILE = "data/processed/alerts.json"

class SimulatedEvent(BaseModel):
    user_id: str
    event_type: str
    threat_type: str

def load_alerts():
    if os.path.exists(ALERTS_FILE):
        with open(ALERTS_FILE, "r") as f:
            return json.load(f)
    return []

def save_alerts(alerts):
    with open(ALERTS_FILE, "w") as f:
        json.dump(alerts, f)

@app.get("/stats")
def get_stats():
    alerts = load_alerts()
    critical_count = sum(1 for a in alerts if a.get("severity") == "Critical")
    avg_risk = sum(a.get("risk_score", 0) for a in alerts) / len(alerts) if alerts else 0
    return {
        "total_events": 500, # Based on generator
        "active_alerts": len(alerts),
        "critical_alerts": critical_count,
        "avg_risk_score": round(avg_risk, 1)
    }

@app.get("/alerts")
def get_alerts():
    return load_alerts()

@app.post("/ingest")
def simulate_attack(event: SimulatedEvent):
    # Live injects a new alert into the system for Demo Day
    alerts = load_alerts()
    new_alert = {
        "id": f"ALT-{len(alerts) + 1000}",
        "timestamp": datetime.now().isoformat(),
        "entity_id": event.user_id,
        "risk_score": 98.0,
        "severity": "Critical",
        "threat_type": event.threat_type,
        "recommendation": ["Immediate Network Isolation", "Invoke Incident Response Playbook"]
    }
    alerts.append(new_alert)
    save_alerts(alerts)
    return {"status": "Threat detected and logged", "alert": new_alert}