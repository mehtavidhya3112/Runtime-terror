import requests

BASE_URL = "http://localhost:8000"

def get_stats():
    try:
        response = requests.get(f"{BASE_URL}/stats")
        return response.json()
    except:
        return {"total_events": 0, "active_alerts": 0, "critical_alerts": 0, "avg_risk_score": 0}

def get_alerts(status=None):
    try:
        params = {"status": status} if status else {}
        response = requests.get(f"{BASE_URL}/alerts", params=params)
        return response.json()
    except:
        return []

def post_simulated_attack(user_id="DEMO-HACKER", event_type="login_bypass", threat_type="data_exfiltration", risk_score=98.0):
    payload = {
        "user_id": user_id,
        "event_type": event_type,
        "threat_type": threat_type,
        "risk_score": risk_score
    }
    try:
        response = requests.post(f"{BASE_URL}/ingest", json=payload)
        return response.status_code == 200
    except:
        return False

def resolve_alert(alert_id):
    try:
        response = requests.post(f"{BASE_URL}/alerts/{alert_id}/resolve")
        return response.status_code == 200
    except:
        return False

def reset_alerts():
    try:
        response = requests.post(f"{BASE_URL}/reset")
        return response.status_code == 200
    except:
        return False