from fastapi import APIRouter, Query
from utils.latency_tracker import latency_tracker

router = APIRouter(
    prefix="/latency",
    tags=["latency"],
)


@router.get("/records")
async def get_latency_records(
    limit: int = Query(default=100, ge=1, le=5000, description="Max records to return"),
):
    """
    Return the last `limit` latency records as JSON.

    Each record contains:
    - **timestamp**: Unix time (s) when the cycle completed
    - **simulation_id**: Active simulation UUID
    - **num_devices**: Number of device algorithms evaluated
    - **consumption_value**: Published consumption value
    - **unit**: Consumption unit
    - **db_fetch_ms**: Time spent fetching data from the database
    - **algorithm_total_ms**: Combined time for all device algorithm evaluations
    - **mqtt_publish_ms**: Time for the MQTT broker publish call
    - **total_cycle_ms**: Full publish-cycle wall time
    - **per_device_algorithm_ms**: Semicolon-separated ms per device
    """
    records = latency_tracker.records()[-limit:]
    return [r.__dict__ for r in records]


@router.get("/summary")
async def get_latency_summary():
    """
    Return statistical summary (min, max, avg, median, p95, p99) in milliseconds
    for each latency phase across all stored records.
    """
    return latency_tracker.summary()


@router.delete("/records")
async def clear_latency_records():
    """
    Clear in-memory latency records and delete `latency_metrics.csv` if present.
    """
    latency_tracker.clear()
    return {"status": "cleared"}
