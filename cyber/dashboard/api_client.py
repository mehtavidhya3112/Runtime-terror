import requests

BASE_URL = "http://localhost:8000"

def get_stats():
    try:
        response = requests.get(f"{BASE_URL}/stats")
        return response.json()
    except:
        return {"total_events": 0, "active_alerts": 0, "critical_alerts": 0, "avg_risk_score": 0}

def get_alerts():
    try:
        response = requests.get(f"{BASE_URL}/alerts")
        return response.json()
    except:
        return []

def post_simulated_attack():
    payload = {
        "user_id": "DEMO-HACKER",
        "event_type": "login_bypass",
        "threat_type": "data_exfiltration"
    }
    try:
        requests.post(f"{BASE_URL}/ingest", json=payload)
        return True
    except:
        return False