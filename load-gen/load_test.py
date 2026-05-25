import requests
import time
import os
import statistics
import sys

TARGET = os.getenv('TARGET_URL', 'http://app-service:5000')
RPS    = int(os.getenv('REQUESTS_PER_SECOND', 10))

latencies = []
errors    = 0
total     = 0

print(f"{'='*55}")
print(f"  Load Generator — Prototipe UTS Cloud (Mekki et al.)")
print(f"{'='*55}")
print(f"  Target  : {TARGET}/compute")
print(f"  RPS     : {RPS} req/s")
print(f"{'='*55}\n")

# Tunggu service ready
print("⏳ Menunggu app-service siap...", flush=True)
for _ in range(30):
    try:
        r = requests.get(f'{TARGET}/health', timeout=3)
        if r.status_code == 200:
            print("✅ app-service siap!\n", flush=True)
            break
    except Exception:
        pass
    time.sleep(2)

print(f"{'Req':>6} | {'Latency':>10} | {'P95':>10} | {'Avg':>10} | {'Errors':>6}")
print(f"{'-'*6}-+-{'-'*10}-+-{'-'*10}-+-{'-'*10}-+-{'-'*6}")

interval = 1.0 / RPS

while True:
    tick = time.time()
    try:
        r = requests.get(f'{TARGET}/compute', timeout=5)
        data = r.json()
        lat  = data.get('latency_ms', 0)
        latencies.append(lat)
        total += 1

        # Print stats setiap 20 request
        if total % 20 == 0:
            p95 = statistics.quantiles(latencies, n=20)[18] if len(latencies) >= 20 else lat
            avg = statistics.mean(latencies)
            print(f"{total:>6} | {lat:>9.1f}ms | {p95:>9.1f}ms | {avg:>9.1f}ms | {errors:>6}", flush=True)

    except requests.exceptions.ConnectionError:
        errors += 1
        print(f"  ⚠️  Connection error (retry {errors})", flush=True)
        time.sleep(2)
    except Exception as e:
        errors += 1
        print(f"  ❌ Error: {e}", flush=True)

    elapsed = time.time() - tick
    sleep_t = max(0, interval - elapsed)
    time.sleep(sleep_t)
