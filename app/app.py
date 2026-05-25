from flask import Flask, jsonify
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time
import math

app = Flask(__name__)

# ── Prometheus metrics ──────────────────────────────────────────
REQUEST_COUNT   = Counter('requests_total', 'Total HTTP Requests', ['endpoint'])
REQUEST_LATENCY = Histogram(
    'request_latency_seconds',
    'Request latency in seconds',
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0]
)

# ── Routes ──────────────────────────────────────────────────────
@app.route('/compute')
def compute():
    """CPU-intensive endpoint — simulasi beban komputasi."""
    REQUEST_COUNT.labels(endpoint='compute').inc()
    start = time.time()

    # CPU-intensive task: hitung sqrt 100.000 iterasi
    result = sum(math.sqrt(i) for i in range(100_000))

    latency = time.time() - start
    REQUEST_LATENCY.observe(latency)

    return jsonify({
        'status': 'ok',
        'result': round(result, 4),
        'latency_ms': round(latency * 1000, 2)
    })

@app.route('/health')
def health():
    """Health check untuk Docker healthcheck."""
    return jsonify({'status': 'healthy'}), 200

@app.route('/metrics')
def metrics():
    """Expose Prometheus metrics."""
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.route('/')
def index():
    return jsonify({
        'service': 'microservice-app',
        'description': 'Prototipe UTS Cloud — Mekki et al. IEEE LCN 2022',
        'endpoints': ['/compute', '/health', '/metrics']
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
