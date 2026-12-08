# Chapter 4 lab files: Docker, Kubernetes and an API gateway

Files for the Chapter 4 lab (Lab 2). Follow the lab instructions from your teacher.

| File | Used for |
|---|---|
| app.py, requirements.txt, Dockerfile | The task-service (Flask + PostgreSQL) and its image |
| .env | Lab password for Docker Compose (`changeme`; never put real secrets here) |
| compose.prod.yaml | Part 1: the "production" stack with Docker Compose |
| kind-config.yaml | Part 2: the local Kubernetes cluster (kind) |
| 00-namespace.yaml to 05-gateway.yaml | Parts 3 to 5: apply them in this order |

Open this repository in a GitHub Codespace (Code > Codespaces > Create codespace) to run everything in your browser.
