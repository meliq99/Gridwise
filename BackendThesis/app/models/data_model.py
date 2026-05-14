from pydantic import BaseModel
from typing import Optional


class DataModel(BaseModel):
    value: float
    unit: Optional[str] = None
    time_unit: Optional[str] = None
    time_speed: Optional[float] = None
    simulation_id: Optional[str] = None
    timestamp: Optional[int] = None
    # Unix time in milliseconds at the moment the backend publishes this message.
    # Frontend can subtract this from its own Date.now() to estimate end-to-end latency.
    published_at_ms: Optional[float] = None
