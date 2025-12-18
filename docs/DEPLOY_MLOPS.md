# Deploying MLOps Stack (Docker + MLflow + DVC + MinIO)

This guide shows quick steps to run the project in Docker with MLflow and DVC using MinIO as artifact storage.

Prerequisites
- Docker & docker-compose installed
- (Optional) dvc installed locally (recommended)

Start services
```bash
# from project root
docker-compose -f docker/docker-compose.yml up -d --build
```

MLflow
- UI: http://localhost:5000
- Backend store: PostgreSQL (configured in compose)
- Artifact store: MinIO (S3) via `s3://mlflow-artifacts`

MinIO
- Console: http://localhost:9001 (default credentials: `minioadmin:minioadmin`)
- S3 endpoint: http://localhost:9000

DVC remote setup (one-time, run after services are up)
```bash
# Ensure dvc is installed (pip install 'dvc[s3]')
# From project root:
# (1) export creds to local shell so dvc can access MinIO
export AWS_ACCESS_KEY_ID=minioadmin
export AWS_SECRET_ACCESS_KEY=minioadmin
export MINIO_ENDPOINT=http://minio:9000

# (2) run helper (this uses docker-compose network; run inside container or adapt endpoint)
sh docker/dvc_setup.sh

# (3) add & push tracked data
# Example:
dvc add data/raw/my_large_file.csv
git add my_large_file.csv.dvc .gitignore
git commit -m "Add raw data via DVC"
dvc push
```

Notes
- `docker/dvc_setup.sh` configures DVC remote in `.dvc/config` to point to MinIO.
- When running `dvc push` from host, ensure MinIO endpoint is reachable (use `http://localhost:9000` and export credentials locally).

Scraper
- The scraper runs inside the `scraper` service image. It uses Chromium (headless or visible depending on config in the script).
- To run locally without Docker:
```bash
pip install -r requirements.txt
python 1_scrapers/selenium_scraper_ver5.py
```

CI / Next steps
- Add GitHub Actions to build images and run tests
- Add MLflow experiment logging in training pipeline (see `mlops/retraining.py`)
- Secure secrets using env files or a secret manager
