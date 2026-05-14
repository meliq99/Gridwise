from sqlmodel import Field, SQLModel, TIMESTAMP, Column, text
import uuid
from datetime import datetime
from typing import Optional


class ConsumptionAlgorithm(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(index=True)
    description: Optional[str] = None
    algorithm_type: str = Field(index=True)
    script: str


class Simulation(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(index=True)
    start_date: datetime = Field(
        sa_column=Column(
            TIMESTAMP(timezone=True),
            nullable=False,
            server_default=text("CURRENT_TIMESTAMP"),
        )
    )
    update_date: datetime = Field(
        sa_column=Column(
            TIMESTAMP(timezone=True),
            nullable=False,
            server_default=text("CURRENT_TIMESTAMP"),
        )
    )
    is_active: bool = Field(index=True)
    output_unit: str = Field(default="W")
    time_unit: str = Field(default="seconds")
    time_speed: float = Field(default=1.0)
    simulation_start_time: Optional[datetime] = None
