DVC example

This folder shows a minimal example to track `data/sample_data.csv` with DVC (using MinIO remote configured earlier).

Commands (run from project root):

1. Initialize DVC (if not already):

```bash
pip install 'dvc[s3]'
dvc init
```

2. Add the sample data to DVC:

```bash
dvc add data/sample_data.csv
git add data/sample_data.csv.dvc .gitignore
git commit -m "Add sample data via DVC"
```

3. Push to remote (after configuring remote via `docker/dvc_setup.sh` and starting MinIO):

```bash
dvc push
```

Notes:
- This README is a local example and assumes MinIO is running as in `docker/docker-compose.yml`.
- Use the helper `sh docker/dvc_setup.sh` to configure remote settings.
