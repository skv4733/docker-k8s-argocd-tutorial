"""
Simple web application for learning Docker, Kubernetes, and Argo CD.
This app demonstrates key concepts you'll encounter in ops work.
"""
import os
from flask import Flask, jsonify

app = Flask(__name__)

# Configuration from environment variables (K8s ConfigMaps/Secrets inject these)
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

@app.route("/")
def home():
    """Main endpoint - returns app info."""
    return jsonify({
        "message": "Hello from Kubernetes!",
        "version": APP_VERSION,
        "environment": ENVIRONMENT,
        "pod_name": os.getenv("POD_NAME", "unknown"),  # Injected by K8s
    })

@app.route("/health")
def health():
    """
    Health check endpoint.

    Kubernetes uses this to determine if your app is healthy.
    - Liveness probe: Is the app alive? (restart if not)
    - Readiness probe: Can the app handle traffic? (remove from service if not)
    """
    return jsonify({"status": "healthy"})

@app.route("/ready")
def ready():
    """
    Readiness check - could check database connections, etc.
    For now, always returns ready.
    """
    return jsonify({"status": "ready"})

if __name__ == "__main__":
    # 0.0.0.0 allows connections from outside the container
    # Port 5000 is Flask's default
    app.run(host="0.0.0.0", port=5002)
