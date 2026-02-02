# =============================================================================
# DOCKERFILE - Blueprint for creating a container image
# =============================================================================
# Think of this like a recipe: each instruction creates a "layer" in the image.
# Layers are cached, so ordering matters for build speed.

# -----------------------------------------------------------------------------
# BASE IMAGE
# -----------------------------------------------------------------------------
# Start from an existing image. python:3.11-slim is a lightweight Python image.
# "slim" variants exclude unnecessary packages, keeping the image small.
#
# Registry format: registry/repository:tag
# - If no registry specified, defaults to Docker Hub
# - Tag is the version (latest, 3.11-slim, etc.)
FROM python:3.11-slim

# -----------------------------------------------------------------------------
# METADATA (optional but good practice)
# -----------------------------------------------------------------------------
LABEL maintainer="your-email@example.com"
LABEL description="Demo app for learning K8s and Argo CD"

# -----------------------------------------------------------------------------
# WORKING DIRECTORY
# -----------------------------------------------------------------------------
# Sets the directory for subsequent commands. Creates it if it doesn't exist.
# This is where your app will live inside the container.
WORKDIR /app

# -----------------------------------------------------------------------------
# COPY DEPENDENCIES FIRST (Layer Caching Optimization)
# -----------------------------------------------------------------------------
# Why copy requirements.txt separately?
# - Docker caches each layer
# - If requirements.txt hasn't changed, Docker reuses the cached pip install
# - This makes rebuilds faster when only your code changes
COPY requirements.txt .

# -----------------------------------------------------------------------------
# INSTALL DEPENDENCIES
# -----------------------------------------------------------------------------
# RUN executes commands during image BUILD (not at runtime)
# --no-cache-dir: Don't store pip's cache (smaller image)
RUN pip install --no-cache-dir -r requirements.txt

# -----------------------------------------------------------------------------
# COPY APPLICATION CODE
# -----------------------------------------------------------------------------
# Copy everything else. This layer changes frequently, so it comes last.
COPY . .

# -----------------------------------------------------------------------------
# EXPOSE PORT
# -----------------------------------------------------------------------------
# Documents which port the app listens on. Doesn't actually publish the port -
# that's done with `docker run -p` or Kubernetes Service.
EXPOSE 5000

# -----------------------------------------------------------------------------
# STARTUP COMMAND
# -----------------------------------------------------------------------------
# CMD defines what runs when the container starts.
# Using array format ["command", "arg1", "arg2"] is preferred (exec form).
CMD ["python", "main.py"]
