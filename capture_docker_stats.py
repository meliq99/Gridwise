"""
capture_docker_stats.py
========================
Script de captura automática de métricas Docker Stats para Gridwise.

Captura CPU% y RAM (MB) de todos los contenedores en 3 estados:
  1. Idle    - sin simulación activa
  2. Active  - simulación corriendo con 5 dispositivos
  3. Stopped - después de detener la simulación

Salida: 3 archivos CSV (uno por estado)

USO:
  1. Asegúrate de que Docker Desktop esté corriendo.
  2. Levanta tu plataforma: docker-compose up -d
  3. Ejecuta este script en cada estado:

     python capture_docker_stats.py idle
     # ...inicia la simulación desde el dashboard...
     python capture_docker_stats.py active
     # ...detén la simulación...
     python capture_docker_stats.py stopped

REQUISITOS:
  Solo necesita Python 3.7+ y Docker instalado. No requiere librerías externas.
"""

import subprocess
import csv
import time
import sys
import re
from datetime import datetime


# ============================================================================
# CONFIGURACIÓN
# ============================================================================
SAMPLES = 30           # Número de muestras a capturar
INTERVAL_SECONDS = 2   # Segundos entre cada muestra (30 × 2s = 60s totales)


def parse_memory(mem_str: str) -> float:
    """
    Convierte un string de memoria de Docker (ej: '85.3MiB', '1.2GiB') a MB.
    """
    mem_str = mem_str.strip()
    match = re.match(r"([\d.]+)\s*(\w+)", mem_str)
    if not match:
        return 0.0
    value = float(match.group(1))
    unit = match.group(2).lower()

    # Conversión a MB
    if unit in ("kib", "kb"):
        return value / 1024
    elif unit in ("mib", "mb"):
        return value
    elif unit in ("gib", "gb"):
        return value * 1024
    elif unit == "b":
        return value / (1024 * 1024)
    return value


def parse_cpu(cpu_str: str) -> float:
    """Extrae el número decimal de un string como '0.45%'."""
    return float(cpu_str.strip().replace("%", ""))


def capture_one_sample():
    """
    Ejecuta `docker stats --no-stream` una vez y devuelve una lista de dicts
    con los datos de cada contenedor.
    """
    cmd = [
        "docker", "stats", "--no-stream",
        "--format", "{{.Name}}|{{.CPUPerc}}|{{.MemUsage}}"
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        print("  Timeout al ejecutar docker stats — reintentando...")
        return []
    except FileNotFoundError:
        print("ERROR: Docker no está instalado o no está en el PATH.")
        sys.exit(1)

    samples = []
    timestamp = datetime.now().isoformat()

    for line in result.stdout.strip().split("\n"):
        if not line.strip():
            continue
        parts = line.split("|")
        if len(parts) != 3:
            continue
        name, cpu, mem_usage = parts
        # mem_usage tiene formato: "85.3MiB / 7.7GiB"
        mem_parts = mem_usage.split("/")
        mem_used = parse_memory(mem_parts[0]) if mem_parts else 0.0

        samples.append({
            "timestamp": timestamp,
            "container": name.strip(),
            "cpu_pct": parse_cpu(cpu),
            "mem_mb": round(mem_used, 2),
        })
    return samples


def capture_state(state_name: str):
    """
    Captura `SAMPLES` muestras separadas por `INTERVAL_SECONDS` segundos
    y las guarda en un archivo CSV.
    """
    filename = f"stats_{state_name}.csv"
    print(f"\n{'='*60}")
    print(f"  Capturando estado: {state_name.upper()}")
    print(f"  Duración estimada: {SAMPLES * INTERVAL_SECONDS} segundos")
    print(f"  Archivo de salida: {filename}")
    print(f"{'='*60}\n")

    all_samples = []
    for i in range(1, SAMPLES + 1):
        samples = capture_one_sample()
        all_samples.extend(samples)
        print(f"  [{i:2d}/{SAMPLES}] {len(samples)} contenedores capturados", end="\r")
        if i < SAMPLES:
            time.sleep(INTERVAL_SECONDS)
    print()

    # Escribir CSV
    if not all_samples:
        print("ADVERTENCIA: No se capturaron muestras. ¿Docker está corriendo?")
        return

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "container", "cpu_pct", "mem_mb"])
        writer.writeheader()
        writer.writerows(all_samples)

    print(f"\n  Captura completa: {len(all_samples)} filas guardadas en {filename}")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("idle", "active", "stopped"):
        print(__doc__)
        print("\nUSO: python capture_docker_stats.py [idle|active|stopped]")
        sys.exit(1)

    state = sys.argv[1]

    instructions = {
        "idle": "Asegúrate de que NO haya simulación activa. Presiona ENTER para empezar...",
        "active": "Inicia la simulación con 5 dispositivos desde el dashboard. Presiona ENTER cuando esté corriendo...",
        "stopped": "Detén la simulación desde el dashboard. Presiona ENTER después de detenerla...",
    }

    input(instructions[state])
    capture_state(state)


if __name__ == "__main__":
    main()
