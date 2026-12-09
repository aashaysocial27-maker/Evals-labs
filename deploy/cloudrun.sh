#!/usr/bin/env bash
# Deploy this track's playground to Cloud Run, straight from this repo. In Cloud Shell:
#   cd ~ && rm -rf evals-labs && git clone -q https://github.com/aashaysocial27-maker/evals-labs && bash evals-labs/deploy/cloudrun.sh
# Another region:  REGION=... bash ...
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
REGION="${REGION:-asia-south1}"
SERVICE="aibl-evals"
PROJECT="$(gcloud config get-value project 2>/dev/null || true)"
if [ -z "$PROJECT" ]; then
  PROJECT="$(gcloud projects list --format='value(projectId)' --limit=1)"
  gcloud config set project "$PROJECT"
fi
echo "Project $PROJECT, region $REGION, service $SERVICE"
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com

d="$HOME/aibl-evals-build"; rm -rf "$d"; mkdir -p "$d"
for p in "$REPO"/*lab; do cp -r "$p" "$d/"; done   # the course packages (llmlab carries the guide bridge)
grep -v -i '^gradio' "$REPO/requirements.txt" > "$d/requirements.txt"
cat > "$d/app.py" <<'PY'
import gradio as gr
from evallab.playground import CSS, build_ui
try:
    from llmlab.guide import HEAD
except ImportError:
    HEAD = None
build_ui().launch(css=CSS, theme=gr.themes.Soft(), ssr_mode=False, head=HEAD)
PY
cat > "$d/Dockerfile" <<'DOCKER'
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt "gradio==6.33.0"
COPY . .
ENV GRADIO_SERVER_NAME=0.0.0.0 PYTHONUNBUFFERED=1 GRADIO_ANALYTICS_ENABLED=False
CMD ["sh", "-c", "GRADIO_SERVER_PORT=${PORT:-7860} exec python app.py"]
DOCKER
printf '__pycache__/\n*.pyc\n.gradio/\n' > "$d/.dockerignore"
gcloud run deploy "$SERVICE" --source "$d" --region "$REGION" --allow-unauthenticated \
  --memory 1Gi --cpu 1 --min-instances 0 --max-instances 2 --session-affinity --timeout 3600 --quiet

echo; echo "Playground URL (send this to Claude):"
echo "evals $(gcloud run services describe "$SERVICE" --region "$REGION" --format 'value(status.url)')"
