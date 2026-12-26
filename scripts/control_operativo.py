#!/usr/bin/env python3
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request

BASE_URL = os.getenv("BASE_URL", "http://localhost:8080").rstrip("/")
TOTAL_REQUESTS = int(os.getenv("TOTAL_REQUESTS", "20"))
EXPECTED_LIMIT = int(os.getenv("EXPECTED_LIMIT", "5"))
MAX_ERROR_RATE = float(os.getenv("MAX_ERROR_RATE", "1.0"))  # %
MAX_P90_MS = float(os.getenv("MAX_P90_MS", "500.0"))  # ms


def percentile(values, p):
    if not values:
        return 0.0
    ordered = sorted(values)
    k = max(0, min(len(ordered) - 1, math.ceil((p / 100.0) * len(ordered)) - 1))
    return ordered[k]


def check_endpoint(path, expect_limit=False):
    url = f"{BASE_URL}{path}"
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            status = resp.status
            body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return False, elapsed_ms, f"HTTP {e.code}"
    except Exception as e:
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return False, elapsed_ms, f"Error de conexión: {e}"

    elapsed_ms = (time.perf_counter() - start) * 1000.0

    if status != 200:
        return False, elapsed_ms, f"HTTP {status} (esperado 200)"

    if expect_limit:
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return False, elapsed_ms, f"JSON inválido: {body}"
        actual_limit = data.get("limite_pedidos")
        if actual_limit != EXPECTED_LIMIT:
            return False, elapsed_ms, f"limite_pedidos={actual_limit} (esperado {EXPECTED_LIMIT})"

    return True, elapsed_ms, "OK"


def main():
    latencies_ms = []
    errors = 0
    error_samples = []

    # Alterna entre /salud y /pedidos/limite hasta completar TOTAL_REQUESTS (>= 20)
    for i in range(TOTAL_REQUESTS):
        if i % 2 == 0:
            ok, ms, detail = check_endpoint("/salud", expect_limit=False)
            route = "/salud"
        else:
            ok, ms, detail = check_endpoint("/pedidos/limite", expect_limit=True)
            route = "/pedidos/limite"

        latencies_ms.append(ms)
        if not ok:
            errors += 1
            if len(error_samples) < 5:
                error_samples.append(f"#{i + 1} {route}: {detail}")

    error_rate = (errors / TOTAL_REQUESTS) * 100.0
    p90_ms = percentile(latencies_ms, 90)
    avg_ms = sum(latencies_ms) / len(latencies_ms) if latencies_ms else 0.0

    print("=== RESULTADOS CONTROL OPERATIVO ===")
    print(f"BASE_URL: {BASE_URL}")
    print(f"Solicitudes totales: {TOTAL_REQUESTS} (incluye /salud y /pedidos/limite)")
    print(f"Límite esperado: {EXPECTED_LIMIT}")
    print(f"Errores: {errors}/{TOTAL_REQUESTS} ({error_rate:.2f}%) | Umbral: <= {MAX_ERROR_RATE:.2f}%")
    print(f"Latencia promedio: {avg_ms:.2f} ms")
    print(f"Latencia p90: {p90_ms:.2f} ms | Umbral: <= {MAX_P90_MS:.2f} ms")

    if error_samples:
        print("Muestras de error:")
        for sample in error_samples:
            print(f"  - {sample}")

    passed = (error_rate <= MAX_ERROR_RATE) and (p90_ms <= MAX_P90_MS)
    if passed:
        print("ESTADO: APROBADO")
        sys.exit(0)
    else:
        print("ESTADO: FALLIDO")
        sys.exit(1)


if __name__ == "__main__":
    main()