#!/bin/sh
# Helper to initialize DVC remote using MinIO (S3-compatible)
# Run this from project root after starting docker-compose

set -e

# Default values — match docker-compose minio credentials
export AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID:-minioadmin}
export AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY:-minioadmin}

# Endpoint (inside docker network)
MINIO_ENDPOINT=${MINIO_ENDPOINT:-http://minio:9000}

# Remote bucket (will be created automatically by dvc if needed)
DVC_BUCKET=${DVC_BUCKET:-dvc-store}

# Remote name
DVC_REMOTE_NAME=${DVC_REMOTE_NAME:-minio-remote}

# Create remote (this will configure .dvc/config)
# Use s3://<bucket>/path style URL

echo "Configuring DVC remote named: $DVC_REMOTE_NAME -> s3://$DVC_BUCKET"

dvc remote remove $DVC_REMOTE_NAME || true

dvc remote add -d $DVC_REMOTE_NAME s3://$DVC_BUCKET

dvc remote modify $DVC_REMOTE_NAME endpointurl $MINIO_ENDPOINT

dvc remote modify $DVC_REMOTE_NAME access_key_id $AWS_ACCESS_KEY_ID

dvc remote modify $DVC_REMOTE_NAME secret_access_key $AWS_SECRET_ACCESS_KEY

dvc remote modify $DVC_REMOTE_NAME use_ssl false

echo "DVC remote configured. You can push data with: dvc push"
