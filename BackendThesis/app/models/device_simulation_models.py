from sqlmodel import Field, SQLModel, Column
from sqlalchemy import JSON
import uuid
from typing import Any, Optional

class DeviceSimulation(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(index=True)
    description: str | None = None
    consumption_value: float
    icon:str | None = None
    is_default: bool = Field(index=True)
    peak_consumption: Optional[float] = None
    cycle_duration: Optional[int] = None
    on_duration: Optional[int] = None
    algorithm_id: uuid.UUID = Field(default=None, foreign_key="consumptionalgorithm.id")
    electric_meter_id: uuid.UUID = Field(default=None, foreign_key="electricmeter.id")
    extra_params: Optional[dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
