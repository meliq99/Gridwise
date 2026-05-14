from pydantic import BaseModel
import uuid
from typing import Any

class DeviceSimulation(BaseModel):
    name: str
    description: str | None = None
    consumption_value: float
    icon: str | None = None
    is_default: bool
    peak_consumption: float | None = None
    cycle_duration: int | None = None
    on_duration: int | None = None
    electric_meter_id: uuid.UUID
    algorithm_id: uuid.UUID
    extra_params: dict[str, Any] | None = None

class DeviceSimulationResponse(DeviceSimulation):
    id: uuid.UUID


