import asyncio
import logging
import time
from models.data_model import DataModel
from services import simulation_service
from repository import electric_meter_repository, device_simulation_repository, simulation_repository
from schemes import device_simulation_schemes, electric_meter_schemes
from utils.unit_converter import watts_to_unit, PowerUnit, get_time_multiplier, TimeUnit
from utils.latency_tracker import latency_tracker, LatencyRecord, ms_since
from uuid import UUID
from sqlmodel import Session

logger = logging.getLogger(__name__)

async def get_simulation_unit(session: Session) -> str:
    """
    Helper function to get the current simulation's output unit.
    This function ensures fresh data by expiring the session cache.
    """
    simulation = await get_current_simulation(session)
    return simulation.output_unit if simulation else "W"


def calculate_simulation_time(simulation) -> int:
    """
    Calculate current simulation time based on speed and start time configuration.
    
    Args:
        simulation: Current simulation object with time configuration
        
    Returns:
        Current simulation time as Unix timestamp (seconds)
    """
    real_time = time.time()
    
    if simulation.simulation_start_time:
        # Use custom start time with speed multiplier
        start_timestamp = simulation.simulation_start_time.timestamp()
        elapsed_real = real_time - start_timestamp
        elapsed_simulation = elapsed_real * simulation.time_speed
        return int(start_timestamp + elapsed_simulation)
    else:
        # Use current real time with speed multiplier
        # Note: For speed > 1.0, this accelerates time
        # For speed < 1.0, this slows down time
        return int(real_time * simulation.time_speed)

def merge_runtime_extra_params(
    device_extra: dict | None,
    *,
    time_unit: str,
    time_speed: float,
    base_interval: float,
    factor: float = 1.0,
) -> dict:
    """Merge per-device/template params with simulation timing keys (timing wins on key clash)."""
    out = dict(device_extra or {})
    out.update(
        {
            "base_interval": base_interval,
            "time_unit": time_unit,
            "time_speed": time_speed,
            "factor": factor,
        }
    )
    return out


def execute_custom_simulation(custom_script: str, current_time: int, base_consumption: float, peak_consumption: float, cycle_duration:int, on_duration: int, extra_params:dict={}) -> float:
    """
        Ejecuta un script custom que define una función `simulate` para calcular el consumo.
        La función `simulate` debe tener la siguiente firma:
        
            simulate(current_time: int, base_consumption: float, peak_consumption: float,
                    cycle_duration: int, on_duration: int, extra_params: dict) -> float
        """
    # Same dict for globals and locals so imports (e.g. itertools.permutations)
    # live in simulate.__globals__ and resolve when the algorithm runs.
    exec_env: dict = {}
    exec(custom_script, exec_env, exec_env)

    if "simulate" not in exec_env:
        raise ValueError("El script debe definir una función 'simulate'.")
    
    simulate_func = exec_env["simulate"]
    return simulate_func(current_time, base_consumption, peak_consumption, cycle_duration, on_duration, extra_params)


async def get_current_simulation(session: Session):
    # Expire all cached objects to ensure fresh data from database
    session.expire_all()
    current_active_simulation = simulation_service.get_first_active_simulation(session)
    return current_active_simulation

async def get_current_electric_meter(session: Session):
    current_active_simulation = await get_current_simulation(session)
    current_electric_meter = electric_meter_repository.get_electric_meter(current_active_simulation.id, session)
    return current_electric_meter

async def get_current_device_simulations(session: Session):
    current_electric_meter = await get_current_electric_meter(session)
    current_device_simulations = device_simulation_repository.get_device_simulations(current_electric_meter.id, session)
    return current_device_simulations

async def get_consumption_algorithms(algorithm_id: UUID, session: Session):
    result = simulation_repository.get_consumption_algorithm_by_id(algorithm_id, session)
    return result.script

# async def calculate_consumption(devices_simulation: list[device_simulation_schemes.DeviceSimulation], current_electric_meter: electric_meter_schemes.ElectricMeter, session):
#     devices_consumption = 0
#     for device_simulation in devices_simulation:
#         consumption_algorithm = await get_consumption_algorithms(device_simulation.algorithm_id, session)
#         print("consumption_algorithm", consumption_algorithm)
#         devices_consumption += device_simulation.consumption_value

#     return devices_consumption + current_electric_meter.base_consumption

async def calculate_consumption(
    devices_simulation: list[device_simulation_schemes.DeviceSimulation],
    current_electric_meter: electric_meter_schemes.ElectricMeter,
    session: Session,
    per_device_times: list | None = None,
) -> float:
    """
    Calculate total consumption in watts.

    Args:
        per_device_times: if a list is passed, per-device algorithm durations
                          (ms) are appended to it for latency tracking.
    """
    devices_consumption = 0

    simulation = await get_current_simulation(session)
    simulation_time = calculate_simulation_time(simulation)
    time_multiplier = get_time_multiplier(simulation.time_unit)

    for device_simulation in devices_simulation:
        custom_script = await get_consumption_algorithms(device_simulation.algorithm_id, session)
        try:
            extra_params = merge_runtime_extra_params(
                getattr(device_simulation, "extra_params", None),
                time_unit=simulation.time_unit,
                time_speed=simulation.time_speed,
                base_interval=time_multiplier,
            )

            t_algo = time.perf_counter()
            device_consumption = execute_custom_simulation(
                custom_script=custom_script,
                current_time=simulation_time,
                base_consumption=device_simulation.consumption_value,
                peak_consumption=device_simulation.peak_consumption,
                cycle_duration=device_simulation.cycle_duration,
                on_duration=device_simulation.on_duration,
                extra_params=extra_params,
            )
            algo_ms = ms_since(t_algo)

            if per_device_times is not None:
                per_device_times.append(algo_ms)

            logger.debug(
                f"Device {device_simulation.id} consumption: {device_consumption}W "
                f"(sim_time: {simulation_time}, algo_ms: {algo_ms:.2f})"
            )
        except Exception as e:
            logger.error(f"Error executing custom simulation for device {device_simulation.id}: {e}")
            device_consumption = 0
            if per_device_times is not None:
                per_device_times.append(0.0)

        devices_consumption += device_consumption

    return devices_consumption + current_electric_meter.base_consumption

async def publish_messages(mqtt_service, session, interval: float = 2.0):
    """
    Background task to publish messages to the MQTT broker at regular intervals.
    Measures and stores latency for each phase of the cycle.
    """
    while True:
        t_cycle = time.perf_counter()
        try:
            # ── Phase 1: DB fetch ──────────────────────────────────────────
            t_db = time.perf_counter()
            current_simulation = await get_current_simulation(session)
            current_device_simulations = await get_current_device_simulations(session)
            current_electric_meter = await get_current_electric_meter(session)
            db_fetch_ms = ms_since(t_db)

            # ── Phase 2: Algorithm evaluation ─────────────────────────────
            per_device_times: list[float] = []
            t_algo = time.perf_counter()
            consumption_watts = await calculate_consumption(
                current_device_simulations,
                current_electric_meter,
                session,
                per_device_times=per_device_times,
            )
            algorithm_total_ms = ms_since(t_algo)

            # ── Prepare payload ───────────────────────────────────────────
            output_unit = current_simulation.output_unit
            consumption_in_output_unit = watts_to_unit(consumption_watts, output_unit)
            simulation_time = calculate_simulation_time(current_simulation)
            published_at_ms = time.time() * 1000.0

            data = DataModel(
                value=consumption_in_output_unit,
                unit=output_unit,
                time_unit=current_simulation.time_unit,
                time_speed=current_simulation.time_speed,
                simulation_id=str(current_simulation.id),
                timestamp=simulation_time,
                published_at_ms=published_at_ms,
            )

            # ── Phase 3: MQTT publish ─────────────────────────────────────
            t_mqtt = time.perf_counter()
            mqtt_service.publish(data.dict())
            mqtt_publish_ms = ms_since(t_mqtt)

            total_cycle_ms = ms_since(t_cycle)

            # ── Record latency ────────────────────────────────────────────
            latency_tracker.add(LatencyRecord(
                timestamp=time.time(),
                simulation_id=str(current_simulation.id),
                num_devices=len(current_device_simulations),
                consumption_value=consumption_in_output_unit,
                unit=output_unit,
                db_fetch_ms=db_fetch_ms,
                algorithm_total_ms=algorithm_total_ms,
                mqtt_publish_ms=mqtt_publish_ms,
                total_cycle_ms=total_cycle_ms,
                per_device_algorithm_ms=";".join(f"{v:.3f}" for v in per_device_times),
            ))

            logger.info(
                f"Published {consumption_in_output_unit:.4f} {output_unit} | "
                f"db={db_fetch_ms:.1f}ms algo={algorithm_total_ms:.1f}ms "
                f"mqtt={mqtt_publish_ms:.1f}ms total={total_cycle_ms:.1f}ms"
            )
        except Exception as e:
            logger.error(f"Error publishing data: {e}")
        await asyncio.sleep(interval)

async def publish_message(mqtt_service, data):
    """
    Single message publish function. 
    Note: This function assumes data is already in the correct unit.
    """
    mqtt_service.publish(data)
    logger.info(f"Published data to {data['subject']}: {data['value']}")
    return data