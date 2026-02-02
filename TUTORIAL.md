# Hands-On Tutorial: Docker → Kubernetes → Argo CD

A step-by-step guide for developers transitioning to ops. Each phase builds
on the previous one.

---

## Prerequisites - Install These Tools

```bash
# 1. Docker Desktop (includes Docker CLI)
#    Download from: https://www.docker.com/products/docker-desktop
#    After install, verify:
docker --version

# 2. kubectl (Kubernetes CLI)
brew install kubectl
kubectl version --client

# 3. minikube (local Kubernetes cluster)
brew install minikube

# 4. Argo CD CLI
brew install argocd
```

---

## PHASE 1: Docker

### Goal: Build and run your app in a container

### Step 1.1 — Run the app locally first (no Docker)

```bash
cd app/
pip3 install -r requirements.txt
python3 main.py
# Visit http://localhost:5000 — you should see JSON output
# Press Ctrl+C to stop
```

### Step 1.2 — Build a Docker image

```bash
# Make sure you're in the app/ directory (where Dockerfile lives)
cd app/

# Build the image
# -t = tag (name:version)
# . = build context (current directory)
docker build -t tutorial-app:1.0.0 .
```

**What just happened?**
- Docker read your Dockerfile line by line
- Each line created a "layer" (cached for speed)
- The result is an image stored locally

```bash
# See your image
docker images | grep tutorial-app
```

### Step 1.3 — Run a container from your image

```bash
# Run the container
# -d = detached (background)
# -p 5000:5000 = map host port 5000 → container port 5000
# --name = give it a friendly name
docker run -d -p 5002:5002 --name my-tutorial-app tutorial-app:1.0.0

# Visit http://localhost:5000 — same app, now in a container!
```

### Step 1.4 — Explore the running container

```bash
# List running containers
docker ps

# View logs (like console output)
docker logs my-tutorial-app

# Open a shell INSIDE the container
docker exec -it my-tutorial-app /bin/bash
# Try: ls, pwd, env, cat requirements.txt
# Type 'exit' to leave

# Stop and remove
docker stop my-tutorial-app
docker rm my-tutorial-app
```

### Step 1.5 — Environment variables with Docker

```bash
# Override config with -e flags (like setting env vars in TeamCity)
docker run -d -p 5000:5000 \
  -e APP_VERSION=2.0.0 \
  -e ENVIRONMENT=staging \
  --name my-tutorial-app tutorial-app:1.0.0

# Visit http://localhost:5000 — notice version and environment changed!

# Clean up
docker stop my-tutorial-app && docker rm my-tutorial-app
```

**Key Takeaways - Phase 1:**
- `docker build` creates an image from a Dockerfile
- `docker run` starts a container from an image
- `-p` maps ports, `-e` sets environment variables
- Containers are isolated — they have their own filesystem and network

---

## PHASE 2: Kubernetes

### Goal: Deploy your containerized app to Kubernetes

### Step 2.1 — Start a local Kubernetes cluster

```bash
# Start minikube (creates a single-node K8s cluster in a VM/container)
minikube start

# Verify it's running
kubectl cluster-info
kubectl get nodes    # Should show one node in "Ready" state
```

### Step 2.2 — Make your Docker image available to minikube

```bash
# minikube has its own Docker daemon. Point your shell to it:
eval $(minikube docker-env)

# Now rebuild your image (this puts it inside minikube's Docker)
cd app/
docker build -t tutorial-app:1.0.0 .

# Verify it's there
docker images | grep tutorial-app
```

### Step 2.3 — Apply Kubernetes manifests

```bash
# Go back to the project root
cd ..

# Apply manifests in order
# (In practice, K8s handles ordering, but this helps understanding)
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

# Or apply everything at once:
# kubectl apply -f k8s/
```

### Step 2.4 — Verify your deployment

```bash
# Check namespace was created
kubectl get namespaces | grep tutorial

# Check all resources in your namespace
kubectl get all -n tutorial-app

# Watch pods come up in real-time
kubectl get pods -n tutorial-app -w
# (Ctrl+C to stop watching)
```

**Expected output:**
```
NAME                            READY   STATUS    RESTARTS   AGE
tutorial-app-5d8f9b7c4-abc12   1/1     Running   0          30s
tutorial-app-5d8f9b7c4-def34   1/1     Running   0          30s
```

### Step 2.5 — Access your app in Kubernetes

```bash
# Method 1: Port forward (quick testing)
kubectl port-forward -n tutorial-app svc/tutorial-app 8080:80
# Visit http://localhost:8080

# Method 2: minikube service (opens browser)
# First change Service type to NodePort in service.yaml, then:
# minikube service tutorial-app -n tutorial-app
```

### Step 2.6 — Debug and explore

```bash
# View pod logs
kubectl logs -n tutorial-app -l app=tutorial

# Describe a pod (detailed info, events, errors)
kubectl describe pod -n tutorial-app -l app=tutorial

# Open a shell in a running pod
kubectl exec -it -n tutorial-app deploy/tutorial-app -- /bin/bash

# Check environment variables (ConfigMap values should be there)
kubectl exec -n tutorial-app deploy/tutorial-app -- env | grep -E "APP_VERSION|ENVIRONMENT|POD_NAME"

# View the ConfigMap
kubectl get configmap -n tutorial-app tutorial-app-config -o yaml
```

### Step 2.7 — See Kubernetes self-healing in action

```bash
# Delete a pod and watch K8s recreate it automatically!
kubectl get pods -n tutorial-app
kubectl delete pod -n tutorial-app <paste-pod-name-here>
kubectl get pods -n tutorial-app
# Notice: a NEW pod appears immediately (different name, same app)
```

### Step 2.8 — Rolling update

```bash
# Simulate a new version by changing the ConfigMap
kubectl edit configmap -n tutorial-app tutorial-app-config
# Change APP_VERSION to "2.0.0", save and exit

# Restart the deployment to pick up the new config
kubectl rollout restart deployment -n tutorial-app tutorial-app
kubectl rollout status deployment -n tutorial-app tutorial-app

# Check the new version
kubectl port-forward -n tutorial-app svc/tutorial-app 8080:80
# Visit http://localhost:8080 — version should be 2.0.0
```

**Key Takeaways - Phase 2:**
- `kubectl apply -f` deploys YAML manifests
- Pods are ephemeral; Deployments keep them running
- Services provide stable networking
- ConfigMaps separate configuration from code
- K8s self-heals — delete a pod, it comes back

---

## PHASE 3: Argo CD (GitOps)

### Goal: Let Argo CD manage deployments from Git

### Step 3.1 — Install Argo CD in your cluster

```bash
# Create the argocd namespace
kubectl create namespace argocd

# Install Argo CD
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Wait for all Argo CD pods to be ready
kubectl wait --for=condition=ready pod --all -n argocd --timeout=120s
```

### Step 3.2 — Access the Argo CD UI

```bash
# Get the initial admin password
argocd admin initial-password -n argocd

# Port-forward the Argo CD server
kubectl port-forward svc/argocd-server -n argocd 8443:443

# Open https://localhost:8443 in your browser
# Username: admin
# Password: (from the command above)
```

### Step 3.3 — Push your code to GitHub

Before Argo CD can watch your repo, the code needs to be in Git:

```bash
# Initialize git repo (from project root)
cd docker-k8s-argocd-tutorial/
git init
git add .
git commit -m "Initial tutorial project"

# Create a repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/docker-k8s-argocd-tutorial.git
git push -u origin main
```

### Step 3.4 — Update the Argo CD Application manifest

Edit `argocd/application.yaml` and replace `YOUR_USERNAME` with your GitHub
username.

### Step 3.5 — Register the app with Argo CD

```bash
# Option A: Apply the Application manifest
kubectl apply -f argocd/application.yaml

# Option B: Use the Argo CD CLI
argocd login localhost:8443 --insecure
argocd app create tutorial-app \
  --repo https://github.com/YOUR_USERNAME/docker-k8s-argocd-tutorial.git \
  --path k8s \
  --dest-server https://kubernetes.default.svc \
  --dest-namespace tutorial-app \
  --sync-policy automated
```

### Step 3.6 — Watch Argo CD in action

1. Open the Argo CD UI at https://localhost:8443
2. You should see your `tutorial-app` application
3. Click on it to see the visual resource tree
4. Status should show **Synced** and **Healthy**

### Step 3.7 — GitOps workflow — change via Git!

This is the magic. Instead of running `kubectl` commands, you change Git:

```bash
# Edit k8s/configmap.yaml
# Change APP_VERSION from "1.0.0" to "3.0.0"

git add k8s/configmap.yaml
git commit -m "Bump app version to 3.0.0"
git push

# Watch the Argo CD UI — it will detect the change and sync automatically!
# (If automated sync is enabled. Otherwise, click "Sync" in the UI.)
```

### Step 3.8 — Rollback via Git

```bash
# Argo CD rollback is just a git revert
git revert HEAD
git push

# Argo CD detects the revert and syncs back to the previous state
```

**Key Takeaways - Phase 3:**
- Argo CD watches Git and keeps the cluster in sync
- Changes go through Git (PRs, reviews, audit trail)
- Rollback = revert a Git commit
- The UI gives visual insight into cluster state
- `selfHeal: true` reverts manual kubectl changes (cluster matches Git)

---

## What to Learn Next

1. **Helm Charts** — Templating for Kubernetes manifests (like variables in YAML)
2. **Kustomize** — Overlay-based customization (built into kubectl)
3. **Secrets Management** — Sealed Secrets, External Secrets Operator
4. **Ingress Controllers** — Route external traffic (nginx-ingress, traefik)
5. **Monitoring** — Prometheus + Grafana for metrics
6. **Logging** — EFK stack (Elasticsearch, Fluentd, Kibana)
7. **CI Integration** — Build images in TeamCity, deploy via Argo CD

---

## Connecting Back to TeamCity

Your CI/CD pipeline now looks like:

```
TeamCity (CI)                          Argo CD (CD)
┌──────────────────────┐              ┌──────────────────────┐
│ 1. Code pushed       │              │ 4. Detects Git change│
│ 2. Build & test      │   ───────►   │ 5. Compares states   │
│ 3. Build Docker image│   (Git push) │ 6. Syncs to cluster  │
│    Push to registry  │              │ 7. Monitors health   │
│    Update K8s YAML   │              │                      │
└──────────────────────┘              └──────────────────────┘
```

TeamCity builds and tests. Argo CD deploys. Git connects them.
