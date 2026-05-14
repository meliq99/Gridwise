from models.simulation_models import ConsumptionAlgorithm

# ============================================================
# ALGORITMOS EXISTENTES
# ============================================================

# ------------------------------------------------------------
# Complejidad: O(1)
# Solo operaciones aritméticas y comparaciones constantes.
# No depende de ningún parámetro de tamaño.
# ------------------------------------------------------------
cyclic_script = """
def simulate(current_time, base_consumption, peak_consumption, cycle_duration, on_duration, extra_params):
    # Complexity: O(1) — arithmetic + single comparison, no loops
    base_interval = extra_params.get("base_interval", 2)
    factor = extra_params.get("factor", 1)
    actual_cycle_duration = cycle_duration * base_interval
    actual_on_duration = on_duration * base_interval
    cycle_position = current_time % actual_cycle_duration
    if cycle_position < actual_on_duration:
        return peak_consumption * factor
    else:
        return base_consumption * factor
"""

cyclic: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Default Cyclic Algorithm",
    description="[O(1)] Ciclo on/off con consumo base y pico. Aritmética pura, sin iteraciones.",
    algorithm_type="cyclic",
    script=cyclic_script,
)

# ------------------------------------------------------------
# Complejidad: O(n)  — n = número de franjas en el schedule
# Itera linealmente sobre la lista de ventanas horarias hasta
# encontrar la franja activa o agotar la lista.
# ------------------------------------------------------------
active_ligthtbulb_script = """
def simulate(current_time, base_consumption, _, __, ___, extra_params):
    # Complexity: O(n) — linear scan over n schedule windows
    schedule = extra_params.get('schedule', [(0, 3600)])
    day_time = current_time % 86400
    for start, end in schedule:          # O(n) worst-case
        if start <= day_time < end:
            return base_consumption
    # Out of schedule -> device is off
    return 0
"""

active: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Default Active Algorithm",
    description="[O(n)] Consume energía según n ventanas horarias; búsqueda lineal sobre el schedule.",
    algorithm_type="active",
    script=active_ligthtbulb_script,
)

# ------------------------------------------------------------
# Complejidad: O(1)
# Dos comparaciones sobre valores escalares fijos.
# ------------------------------------------------------------
tv_script = """
def simulate(current_time, base_consumption, peak_consumption, __, ___, extra_params):
    # Complexity: O(1) — two scalar comparisons, no loops
    peak_start = extra_params.get('peak_start', 18*3600)
    peak_end   = extra_params.get('peak_end', 23*3600)
    standby    = extra_params.get('standby_consumption', base_consumption * 0.1)
    day_time   = current_time % 86400
    if peak_start <= day_time < peak_end:
        return peak_consumption
    elif peak_end <= day_time or day_time < peak_start:
        return standby
    else:
        return 0
"""

schedule: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Default Schedule Algorithm.",
    description="[O(1)] Horas pico con consumo pico, standby fuera de pico. Sin iteraciones.",
    algorithm_type="schedule",
    script=tv_script,
)

# ------------------------------------------------------------
# Complejidad: O(1)
# Evaluación de una fórmula cuadrática escalar (no loop).
# ------------------------------------------------------------
fan_script = """
def simulate(current_time, base_consumption, peak_consumption, _, __, extra_params):
    # Complexity: O(1) — single formula evaluation, no loops
    speed = float(extra_params.get('speed', 1))
    # Clamp to expected discrete range [1, 3]
    speed = max(1, min(3, speed))
    # Quadratic mapping with exact endpoints:
    # speed=1 -> factor=0 (base), speed=2 -> 0.25, speed=3 -> 1 (peak)
    factor = ((speed - 1) / 2) ** 3
    return base_consumption + (peak_consumption - base_consumption) * factor
"""

vcyclic: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Ventilador Velocidad",
    description="[O(1)] Consumo cuadrático según velocidad. Fórmula escalar pura.",
    algorithm_type="speed-based",
    script=fan_script,
)

# ------------------------------------------------------------
# Complejidad: O(1)
# Tres comparaciones sobre rangos temporales fijos.
# ------------------------------------------------------------
coffee_script = """
def simulate(current_time, base_consumption, peak_consumption, _, __, extra_params):
    # Complexity: O(1) — three fixed comparisons, no loops
    brew_start    = extra_params.get('brew_start', 8*3600)
    brew_duration = extra_params.get('brew_duration', 300)
    keep_duration = extra_params.get('keep_duration', 3600)
    t = current_time % 86400
    if brew_start <= t < brew_start + brew_duration:
        return peak_consumption
    elif brew_start + brew_duration <= t < brew_start + brew_duration + keep_duration:
        return base_consumption * 0.5
    else:
        return 0
"""

cactive: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Cafetera Brewing/Mantener",
    description="[O(1)] Ciclo brew-pico + mantener-caliente. Comparaciones constantes.",
    algorithm_type="cycle",
    script=coffee_script,
)

# ------------------------------------------------------------
# Complejidad: O(1)
# Módulo + comparación escalar.
# ------------------------------------------------------------
phone_script = """
def simulate(current_time, base_consumption, peak_consumption, _, _, extra_params):
    # Complexity: O(1) — modulo + single comparison, no loops
    active_interval = extra_params.get('active_interval', 600)
    pos = current_time % 3600
    if pos < active_interval:
        return peak_consumption
    else:
        return base_consumption * 0.2
"""

sactive: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Smartphone Ciclo Activo/Standby",
    description="[O(1)] Actividad periódica por hora. Aritmética y comparación constante.",
    algorithm_type="cyclic",
    script=phone_script,
)

# ------------------------------------------------------------
# Complejidad: O(1)
# Una llamada a random.uniform + multiplicación escalar.
# ------------------------------------------------------------
wifi_script = """
import random

def simulate(current_time, base_consumption, _, _, _, extra_params):
    # Complexity: O(1) — one RNG call + scalar multiply, no loops
    variation = random.uniform(-0.05, 0.05)
    return base_consumption * (1 + variation)
"""

wactive: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Router WiFi Constante",
    description="[O(1)] Consumo base con variación aleatoria de ±5%. Sin iteraciones.",
    algorithm_type="constant",
    script=wifi_script,
)

# ============================================================
# NUEVOS ALGORITMOS — otras clases de complejidad
# Cada uno modela un electrodoméstico real; la complejidad surge
# de la lógica propia del dispositivo, no de un bucle artificial.
# ============================================================

# ------------------------------------------------------------
# Electrodoméstico: Termostato inteligente (e.g. Nest, Ecobee)
# Complejidad: O(log n)  — n = n_setpoints (defecto 48)
#
# Un termostato inteligente tiene n setpoints programados a lo
# largo del día (e.g. cada 30 min → 48 franjas).  Para conocer
# la temperatura objetivo en el instante actual hace una búsqueda
# binaria sobre esa tabla ordenada por hora.  El error entre la
# temperatura actual y el setpoint determina la potencia del
# compresor/resistencia (base ≈ 150 W, pico ≈ 3 500 W).
# ------------------------------------------------------------
smart_thermostat_script = """
def simulate(current_time, base_consumption, peak_consumption, cycle_duration, on_duration, extra_params):
    # Complexity: O(log n) — binary search over n sorted daily setpoints
    # Appliance: smart thermostat / HVAC controller (150–3500 W)
    n = extra_params.get("n_setpoints", 48)
    current_temp  = extra_params.get("current_temp_c", 22.0)

    # Build n evenly-spaced (second_of_day, target_temp) pairs
    # Temperature swings between setpoint_low and setpoint_high
    setpoint_low  = extra_params.get("setpoint_low",  18.0)
    setpoint_high = extra_params.get("setpoint_high", 24.0)
    setpoints = [
        (int(i * 86400 / n),
         setpoint_low + (setpoint_high - setpoint_low) * abs((2 * i / n) - 1))
        for i in range(n)
    ]

    # Binary search: find the active setpoint for current time of day
    day_time = current_time % 86400
    lo, hi = 0, len(setpoints) - 1
    target_temp = setpoints[0][1]
    while lo <= hi:
        mid = (lo + hi) // 2
        if setpoints[mid][0] <= day_time:
            target_temp = setpoints[mid][1]
            lo = mid + 1
        else:
            hi = mid - 1

    # Power proportional to temperature error (PID-like, simplified)
    error = abs(current_temp - target_temp)
    if error < 0.5:
        return base_consumption           # fan only, compressor off
    fraction = min(error / 5.0, 1.0)     # full power at 5°C error
    return base_consumption + (peak_consumption - base_consumption) * fraction
"""

log_n_algo: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Termostato Inteligente (O log n)",
    description=(
        "[O(log n)] Termostato smart con n setpoints diarios. "
        "Búsqueda binaria para hallar la temperatura objetivo y calcular "
        "la potencia del compresor/resistencia según el error térmico. "
        "base≈150W, pico≈3500W."
    ),
    algorithm_type="log_n",
    script=smart_thermostat_script,
)

# ------------------------------------------------------------
# Electrodoméstico: Aire acondicionado inverter con historial
# Complejidad: O(n log n)  — n = n_samples (defecto 128)
#
# Un AC inverter moderno acumula n lecturas de temperatura
# ambiente del último intervalo, las ordena para obtener la
# mediana filtrada (robusta a picos de sensor), y ajusta la
# velocidad del compresor según la diferencia con el setpoint.
# Consumo típico: 800 W (idle) – 2 500 W (máx).
# ------------------------------------------------------------
ac_inverter_script = """
import random

def simulate(current_time, base_consumption, peak_consumption, cycle_duration, on_duration, extra_params):
    # Complexity: O(n log n) — sort n ambient-temp readings to find filtered median
    # Appliance: inverter air conditioner (800–2500 W)
    n          = extra_params.get("n_samples", 128)
    setpoint   = extra_params.get("setpoint_c", 22.0)

    # Simulate n noisy temperature sensor readings around a base ambient temp
    random.seed(current_time % (2**31))
    base_ambient = extra_params.get("base_ambient_c", 28.0)
    readings = [base_ambient + random.gauss(0, 1.5) for _ in range(n)]
    readings.sort()           # Timsort O(n log n) — median filter
    median_temp = readings[n // 2]

    # Inverter modulates power continuously (not on/off)
    error = median_temp - setpoint
    if error <= 0:
        return base_consumption * 0.3   # below setpoint, minimal run
    fraction = min(error / 8.0, 1.0)   # full blast at 8°C above setpoint
    return base_consumption + (peak_consumption - base_consumption) * fraction
"""

nlogn_algo: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Aire Acondicionado Inverter (O n log n)",
    description=(
        "[O(n log n)] AC inverter que ordena n lecturas de temperatura "
        "para obtener la mediana filtrada y modular la velocidad del "
        "compresor en función del error térmico. base≈800W, pico≈2500W."
    ),
    algorithm_type="n_log_n",
    script=ac_inverter_script,
)

# ------------------------------------------------------------
# Electrodoméstico: Sistema de baterías doméstico (BMS)
# Complejidad: O(n²)  — n = n_cells (defecto 32)
#
# Un Battery Management System balancea n celdas de Li-ion:
# compara cada celda contra todas las demás para detectar
# desbalance de voltaje y calcular la corriente de balanceo.
# El consumo del balanceo activo escala con el desbalance total.
# Consumo típico del BMS: 20 W (standby) – 200 W (balanceo activo).
# ------------------------------------------------------------
battery_bms_script = """
def simulate(current_time, base_consumption, peak_consumption, cycle_duration, on_duration, extra_params):
    # Complexity: O(n^2) — pairwise cell-voltage comparison for active balancing
    # Appliance: home battery BMS (20–200 W balancing power)
    n          = extra_params.get("n_cells", 32)
    nominal_v  = extra_params.get("nominal_v", 3.7)   # V per cell
    tolerance  = extra_params.get("tolerance_mv", 20) # mV imbalance threshold

    # Simulate cell voltages with slow drift based on sim time
    import math
    cells = [
        nominal_v + 0.05 * math.sin(2 * math.pi * (i + current_time / 3600) / n)
        for i in range(n)
    ]

    # Pairwise voltage difference check — O(n^2)
    imbalance_sum = 0.0
    for i in range(n):
        for j in range(n):
            diff_mv = abs(cells[i] - cells[j]) * 1000  # convert to mV
            if diff_mv > tolerance:
                imbalance_sum += diff_mv

    # Balancing power proportional to total imbalance energy
    max_imbalance = n * n * 500.0   # mV, worst-case reference
    fraction = min(imbalance_sum / max_imbalance, 1.0)
    return base_consumption + (peak_consumption - base_consumption) * fraction
"""

n2_algo: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Sistema de Baterías BMS (O n²)",
    description=(
        "[O(n²)] BMS de batería doméstica que compara los voltajes de n "
        "celdas por pares para detectar desbalance y calcular la potencia "
        "de balanceo activo. base≈20W, pico≈200W."
    ),
    algorithm_type="n_squared",
    script=battery_bms_script,
)

# ------------------------------------------------------------
# Electrodoméstico: Motor industrial trifásico con flujo de carga
# Complejidad: O(n³)  — n = n_nodes (defecto 10)
#
# Un variador de frecuencia (VFD) para motor industrial calcula
# el flujo de potencia en una microrred de n nodos resolviendo
# Y·V = I mediante producto matricial (simplificado). La traza
# de la matriz resultado representa la potencia activa total.
# Consumo típico: 750 W – 5 500 W según carga.
# ------------------------------------------------------------
industrial_motor_script = """
def simulate(current_time, base_consumption, peak_consumption, cycle_duration, on_duration, extra_params):
    # Complexity: O(n^3) — matrix multiply for n-node power-flow (VFD motor)
    # Appliance: variable-frequency drive + 3-phase industrial motor (750–5500 W)
    import math
    n    = extra_params.get("n_nodes", 10)
    freq = extra_params.get("freq_hz", 50.0)

    # Simulate load demand varying with time (e.g. conveyor belt cycle)
    cycle_pos = current_time % max(cycle_duration, 1)
    load_factor = 0.4 + 0.6 * abs(math.sin(math.pi * cycle_pos / max(on_duration, 1)))

    # Admittance matrix Y (n×n) — symmetric, diagonally dominant
    Y = [
        [base_consumption / ((abs(i - j) + 1) * n) for j in range(n)]
        for i in range(n)
    ]
    # Voltage vector V scaled by load_factor
    V = [
        [peak_consumption * load_factor / (n * (j + 1)) for j in range(n)]
        for i in range(n)
    ]
    # Current I = Y × V — O(n^3)
    I = [[sum(Y[i][k] * V[k][j] for k in range(n)) for j in range(n)] for i in range(n)]

    # Active power = trace of I (diagonal sum)
    power = sum(I[i][i] for i in range(n))
    return max(abs(power), base_consumption * 0.1)
"""

n3_algo: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Motor Industrial con VFD (O n³)",
    description=(
        "[O(n³)] Variador de frecuencia para motor trifásico: calcula flujo "
        "de potencia en n nodos mediante producto matricial Y×V. "
        "base≈750W, pico≈5500W."
    ),
    algorithm_type="n_cubed",
    script=industrial_motor_script,
)

# ------------------------------------------------------------
# Electrodoméstico: Gestor de energía del hogar (HEMS)
# Complejidad: O(2^n)  — n = n_devices (defecto 16, máx 20)
#
# Un Home Energy Management System decide qué subconjunto de n
# electrodomésticos activar para maximizar el uso de excedente
# solar sin superar la potencia contratada. Evalúa los 2^n
# subconjuntos posibles y reporta la carga total del conjunto
# óptimo (knapsack de energía). Consumo del controlador: ~10 W;
# carga resultante gestionada: base – pico del contrato.
# ------------------------------------------------------------
hems_script = """
def simulate(current_time, base_consumption, peak_consumption, cycle_duration, on_duration, extra_params):
    # Complexity: O(2^n) — enumerate all 2^n device subsets (energy knapsack)
    # Appliance: Home Energy Management System controller
    # n capped at 20; default 16  →  65 536 iterations
    n           = min(extra_params.get("n_devices", 16), 20)
    power_cap   = extra_params.get("power_cap_w", peak_consumption)
    solar_now   = extra_params.get("solar_w", base_consumption * 0.5)

    # Each device has a fixed watt load (evenly distributed between base and peak)
    device_loads = [
        base_consumption * (0.3 + 0.7 * i / max(n - 1, 1))
        for i in range(n)
    ]

    # Find the subset whose total load is <= power_cap and closest to solar surplus
    target    = solar_now
    best_diff = float('inf')
    best_load = 0.0
    for mask in range(1 << n):                  # 2^n iterations
        total = sum(device_loads[i] for i in range(n) if mask & (1 << i))
        if total <= power_cap:
            diff = abs(total - target)
            if diff < best_diff:
                best_diff = diff
                best_load = total

    return best_load if best_load > 0 else base_consumption * 0.1
"""

exp2_algo: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Gestor de Energía del Hogar HEMS (O 2^n)",
    description=(
        "[O(2^n)] HEMS que evalúa 2^n subconjuntos de n electrodomésticos "
        "para maximizar el uso del excedente solar sin superar la potencia "
        "contratada (energy knapsack). base≈10W ctrl, pico≈contrato."
    ),
    algorithm_type="exponential_2n",
    script=hems_script,
)

# ------------------------------------------------------------
# Electrodoméstico: Lavadora inteligente con optimización de ciclos
# Complejidad: O(n!)  — n = n_phases (defecto 7, máx 9)
#
# Una lavadora de alta eficiencia puede reordenar sus n fases
# (prelavado, lavado principal, aclarado 1-3, centrifugado,
# descarga) para minimizar el pico de potencia cuando comparte
# circuito con otros electrodomésticos. Evalúa todas las n!
# permutaciones del plan de ciclo y elige la de menor pico.
# Consumo típico: 500 W (motor) – 2 000 W (resistencia de agua).
# ------------------------------------------------------------
smart_washer_script = """
from itertools import permutations

def simulate(current_time, base_consumption, peak_consumption, cycle_duration, on_duration, extra_params):
    # Complexity: O(n!) — exhaustive search over all permutations of n wash phases
    # Appliance: smart washing machine (500–2000 W)
    # n capped at 9; default 7  →  5 040 permutations
    n = min(extra_params.get("n_phases", 7), 9)

    # Each phase has a characteristic power draw (W)
    # e.g. [prewash, heat, main_wash, rinse1, rinse2, spin_low, spin_high]
    phase_powers = [
        base_consumption * (0.4 + 0.9 * i / max(n - 1, 1))
        for i in range(n)
    ]

    # Find the permutation whose running-sum peak is minimum
    # (models interleaving with other loads on the same circuit)
    other_load = extra_params.get("other_load_w", base_consumption * 0.3)
    best_peak  = float('inf')
    best_start = phase_powers[0] if phase_powers else base_consumption

    for perm in permutations(phase_powers):     # n! iterations
        running   = other_load
        local_peak = running
        for pw in perm:
            running += pw
            if running > local_peak:
                local_peak = running
            running -= pw                       # phase ends, load drops
        if local_peak < best_peak:
            best_peak  = local_peak
            best_start = perm[0]

    # Return the power of the first phase in the optimal schedule
    return best_start
"""

factorial_algo: ConsumptionAlgorithm = ConsumptionAlgorithm(
    name="Lavadora Inteligente Optimización de Ciclos (O n!)",
    description=(
        "[O(n!)] Lavadora smart que evalúa las n! permutaciones de sus "
        "n fases de lavado para minimizar el pico de potencia compartida. "
        "base≈500W, pico≈2000W."
    ),
    algorithm_type="factorial",
    script=smart_washer_script,
)
