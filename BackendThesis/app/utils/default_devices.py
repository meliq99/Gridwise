from models.settings_models import Device

# Nevera de 300 L clase A++ (datos reales):
#   · Compresor encendido: ~150 W
#   · Compresor apagado (ventilador + electrónica): ~30 W
#   · Ciclo típico: 40 min total, ~14 min encendido (duty cycle ≈ 35 %)
#   · Consumo promedio: 30×0.65 + 150×0.35 ≈ 72 W → ~630 kWh/año ✓
refrigerator: Device = Device(
    name="Refrigerator",
    description="300 L household refrigerator A++. Compressor cycles on/off with ~35 % duty cycle. ~630 kWh/year.",
    consumption_value=30,    # W — compresor OFF (ventilador + electrónica + luz interior)
    icon="refrigerator",
    is_default=True,
    peak_consumption=150,    # W — compresor ON (motor + compresor hermético)
    cycle_duration=2400,       # seg — 40 min de ciclo total (ciclo típico nevera doméstica)
    on_duration=840,           # seg — 14 min encendido = 35 % duty cycle
)


# Bombilla LED de 9 W ≡ 60 W incandescente (fuente: EnergySage / NRG Resource):
#   · Consumo activo: 9 W
#   · Sin consumo real en standby (el algoritmo retorna 10 W hardcodeado)
lightbulb: Device = Device(
    name="LED Lightbulb",
    description="9 W LED bulb, equivalent to 60 W incandescent (~800 lm). Consumes only when scheduled.",
    consumption_value=9,     # W — potencia activa (único valor que usa este algoritmo)
    icon="lightbulb",
    is_default=True,
    peak_consumption=9,      # W — no usado por el algoritmo active; se iguala a base
    cycle_duration=1,          # no usado por el algoritmo active
    on_duration=1,             # no usado por el algoritmo active
    extra_params={"schedule": [[64800, 82800]]},  # 18:00–23:00 (seconds of day)
)


# Smart TV 50" LED (Samsung/LG, EnergyStar 2024):
#   · Visualización activa: ~120 W
#   · Standby: ~1-2 W  → base = standby / 0.1 = 15 W
#   · Con base=15: standby = 15 × 0.1 = 1.5 W ✓
tv: Device = Device(
    name="Smart TV",
    description="50\" LED Smart TV. Active: ~120 W (18-23 h), standby: ~1.5 W (rest of day). ~150 kWh/year.",
    consumption_value=15,    # W — base; el algoritmo calcula standby = 15 × 0.1 = 1.5 W
    icon="tv",
    is_default=True,
    peak_consumption=120,    # W — consumo durante visualización (18-23 h)
    cycle_duration=1,          # no usado por el algoritmo schedule
    on_duration=1,             # no usado por el algoritmo schedule
)


# Ventilador de techo 52" (datos Silicon Valley Power / EnergyStar):
#   · Velocidad baja:  ~15-20 W
#   · Velocidad media: ~35-40 W
#   · Velocidad alta:  ~60-75 W
fan: Device = Device(
    name="Ceiling Fan",
    description="52\" ceiling fan with 3 speed settings. Low: ~20 W, Medium: ~37 W, High: 65 W.",
    consumption_value=15,    # W — consumo mínimo (velocidad base de la fórmula cuadrática)
    icon="fan",
    is_default=True,
    peak_consumption=65,     # W — consumo máximo a velocidad 3
    cycle_duration=1,          # no usado por el algoritmo vcyclic
    on_duration=1,             # no usado por el algoritmo vcyclic
    extra_params={"speed": 2},  # medium speed (~37 W per algorithm curve)
)


# Cargador USB-C PD 25 W (fuente: fabricantes Apple, Samsung, Anker):
#   · Carga rápida: ~20 W (USB-C PD 20 W)
#   · Cargador en standby (teléfono desconectado o carga completa): ~1 W
#   · Con base=5: standby = 5 × 0.2 = 1 W ✓
smartphone: Device = Device(
    name="Smartphone Charger",
    description="USB-C Power Delivery 20W charger. Fast charge: 20 W (10 min/h), idle: 1 W.",
    consumption_value=5,     # W — base; el algoritmo calcula standby = 5 × 0.2 = 1 W
    icon="smartphone",
    is_default=True,
    peak_consumption=20,     # W — carga rápida USB-C PD 20 W
    cycle_duration=1,          # no usado por el algoritmo sactive
    on_duration=1,             # no usado por el algoritmo sactive
)


# Cafetera de goteo de 10 tazas (datos DaftLogic / Silicon Valley Power):
#   · Brewing: ~1000 W (resistencia de calefacción)
#   · Keep-warm (placa caliente): ~60 W
#   · Con base=120: keep-warm = 120 × 0.5 = 60 W ✓
coffeemaker: Device = Device(
    name="Coffee Maker (10-cup)",
    description="10-cup drip coffee maker. Brewing: 1000 W (5 min), keep-warm plate: 60 W (1 h), off otherwise.",
    consumption_value=120,   # W — base; el algoritmo calcula keep-warm = 120 × 0.5 = 60 W
    icon="coffee",
    is_default=True,
    peak_consumption=1000,   # W — potencia durante el ciclo de infusión
    cycle_duration=1,          # no usado por el algoritmo cactive
    on_duration=1,             # no usado por el algoritmo cactive
)


# Router WiFi doméstico (TP-Link, ASUS AC1750, fuente: EnergySage / DaftLogic):
#   · Idle / tráfico ligero: ~6 W
#   · Carga alta (múltiples streams 4K): ~15 W
#   · Patrón: ráfagas de ~1 min de pico cada 5 min (duty cycle ~20 %)
#   · Consumo promedio: 6×0.8 + 15×0.2 = 4.8 + 3 ≈ 7.8 W → ~68 kWh/año ✓
wifi: Device = Device(
    name="WiFi Router",
    description="Home WiFi router AC1750. Idle: 6 W, heavy traffic burst: 15 W (20 % duty cycle). ~68 kWh/year.",
    consumption_value=6,     # W — consumo idle / tráfico ligero
    icon="wifi",
    is_default=True,
    peak_consumption=15,     # W — consumo en ráfaga de tráfico intenso
    cycle_duration=300,        # seg — ciclo de 5 minutos (patrón de tráfico típico)
    on_duration=60,            # seg — 1 min de pico por ciclo = 20 % duty cycle
)

# Backfill for DBs created before extra_params existed (matched by template name).
DEVICE_TEMPLATE_EXTRA_PARAMS: dict[str, dict] = {
    "LED Lightbulb": {"schedule": [[64800, 82800]]},
    "Ceiling Fan": {"speed": 2},
}