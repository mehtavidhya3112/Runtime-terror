from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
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
    risk_score: Optional[float] = 98.0

def get_severity(risk_score: float) -> str:
    if risk_score >= 90:
        return "Critical"
    elif risk_score >= 75:
        return "High"
    elif risk_score >= 50:
        return "Medium"
    else:
        return "Low"

def load_knowledge_base():
    kb_file = os.path.join("core", "knowledge_base.json")
    if os.path.exists(kb_file):
        with open(kb_file, "r") as f:
            return json.load(f)
    return {}

def load_alerts():
    if os.path.exists(ALERTS_FILE):
        with open(ALERTS_FILE, "r") as f:
            try:
                alerts = json.load(f)
            except json.JSONDecodeError:
                return []
            # Normalize alerts to ensure they have all fields
            updated = False
            for alert in alerts:
                if "status" not in alert:
                    alert["status"] = "Active"
                    updated = True
                if "risk_score" not in alert:
                    alert["risk_score"] = 50.0
                    updated = True
                if "severity" not in alert or alert.get("severity") == "":
                    alert["severity"] = get_severity(alert["risk_score"])
                    updated = True
            if updated:
                save_alerts(alerts)
            return alerts
    return []

def save_alerts(alerts):
    os.makedirs(os.path.dirname(ALERTS_FILE), exist_ok=True)
    with open(ALERTS_FILE, "w") as f:
        json.dump(alerts, f, indent=4)

@app.get("/stats")
def get_stats():
    alerts = load_alerts()
    active_alerts = [a for a in alerts if a.get("status") == "Active"]
    critical_count = sum(1 for a in active_alerts if a.get("severity") == "Critical")
    avg_risk = sum(a.get("risk_score", 0) for a in active_alerts) / len(active_alerts) if active_alerts else 0
    return {
        "total_events": 500, # Based on generator
        "active_alerts": len(active_alerts),
        "critical_alerts": critical_count,
        "avg_risk_score": round(avg_risk, 1)
    }

@app.get("/alerts")
def get_alerts(status: Optional[str] = None):
    alerts = load_alerts()
    if status:
        return [a for a in alerts if a.get("status") == status]
    return alerts

@app.post("/ingest")
def simulate_attack(event: SimulatedEvent):
    # Live injects a new alert into the system for Demo Day
    alerts = load_alerts()
    
    # Resolve recommendations dynamically from knowledge base
    kb = load_knowledge_base()
    threat = event.threat_type.lower()
    if "exfil" in threat:
        kb_key = "exfiltration"
    elif "brute" in threat:
        kb_key = "brute_force"
    elif "port" in threat:
        kb_key = "port_scan"
    elif "travel" in threat:
        kb_key = "impossible_travel"
    else:
        kb_key = threat
        
    recommendations = kb.get(kb_key, kb.get("unknown_anomaly", ["Investigate event logs immediately", "Escalate to analyst"]))
    
    risk = event.risk_score if event.risk_score is not None else 98.0
    severity = get_severity(risk)
    
    new_alert = {
        "id": f"ALT-{len(alerts) + 1000}",
        "timestamp": datetime.now().isoformat(),
        "entity_id": event.user_id,
        "risk_score": risk,
        "severity": severity,
        "threat_type": event.threat_type,
        "status": "Active",
        "recommendation": recommendations
    }
    alerts.append(new_alert)
    save_alerts(alerts)
    return {"status": "Threat detected and logged", "alert": new_alert}

@app.post("/alerts/{alert_id}/resolve")
def resolve_alert(alert_id: str):
    alerts = load_alerts()
    found = False
    for alert in alerts:
        if alert.get("id") == alert_id:
            alert["status"] = "Resolved"
            alert["resolved_at"] = datetime.now().isoformat()
            found = True
            break
    if not found:
        raise HTTPException(status_code=404, detail="Alert not found")
    save_alerts(alerts)
    return {"status": "Alert resolved", "alert_id": alert_id}

@app.post("/reset")
def reset_database():
    try:
        from data.generator.run_generation import generate_data
        generate_data()
        return {"status": "Database reset successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reset database: {str(e)}")