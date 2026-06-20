from pydantic import BaseModel, Field
from typing import Optional

class LogEvent(BaseModel):
    timestamp: str
    source_ip: str
    user_id: str
    event_type: str
    status: str
    bytes_transferred: int
    geo_location: str
    device_id: str

class Alert(BaseModel):
    id: str
    timestamp: str
    entity_id: str
    risk_score: float
    severity: str
    threat_type: str
    recommendation: list[str]