# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a hands-on tutorial teaching Docker, Kubernetes, and Argo CD through a simple Flask application.
The tutorial progresses through three phases: containerization, orchestration, and GitOps deployment.

## Common Commands

### Local Development (no Docker)
```bash
cd app/
pip install -r requirements.txt
python main.py
# App runs on http://localhost:5002
```

### Docker
```bash
cd app/
docker build -t tutorial-app:1.0.0 .
docker run -d -p 5002:5002 --name my-tutorial-app tutorial-app:1.0.0
```

### Kubernetes (minikube)
```bash
# Start cluster and configure Docker
minikube start
eval $(minikube docker-env)

# Build image inside minikube's Docker daemon
cd app/ && docker build -t tutorial-app:1.0.0 .

# Deploy all manifests
kubectl apply -f k8s/

# Access the app
kubectl port-forward -n tutorial-app svc/tutorial-app 8080:80
```

### Argo CD
```bash
# Install Argo CD
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Get initial password and access UI
argocd admin initial-password -n argocd
kubectl port-forward svc/argocd-server -n argocd 8443:443
# UI at https://localhost:8443 (user: admin)

# Register the application
kubectl apply -f argocd/application.yaml
```

## Architecture

```
app/                    # Flask application
├── main.py            # Endpoints: /, /health, /ready
├── Dockerfile         # Python 3.11-slim based image
└── requirements.txt   # Flask 3.0.0

k8s/                   # Kubernetes manifests (applied in order)
├── namespace.yaml     # tutorial-app namespace
├── configmap.yaml     # APP_VERSION, ENVIRONMENT vars
├── deployment.yaml    # 3 replicas, health probes, resource limits
└── service.yaml       # ClusterIP on port 80 → container 5002

argocd/
└── application.yaml   # GitOps config (requires YOUR_USERNAME update)
```

## Key Configuration

- **Namespace**: `tutorial-app`
- **Container port**: 5002 (app/main.py)
- **Service port**: 80 → targetPort 5002
- **Replicas**: 3
- **Health endpoints**: `/health` (liveness), `/ready` (readiness)

## Notes

- The `argocd/application.yaml` contains a placeholder `YOUR_USERNAME` that must be replaced with the actual GitHub username before use
- When using minikube, run `eval $(minikube docker-env)` before building images so they're available to the cluster
- The Dockerfile EXPOSE directive shows 5000, but the app actually runs on port 5002 in main.py
