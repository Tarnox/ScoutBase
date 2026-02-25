#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/opt/scout-inventory"
REPO_URL="${REPO_URL:-}"
DOMAIN="${DOMAIN:-}"
ACME_EMAIL="${ACME_EMAIL:-}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-}"
JWT_SECRET="${JWT_SECRET:-}"

if [[ $EUID -ne 0 ]]; then
  echo "Please run as root (or with sudo)."
  exit 1
fi

if [[ -z "${DOMAIN}" ]]; then
  echo "Set DOMAIN, e.g.: DOMAIN=inventory.example.org"
  exit 1
fi
if [[ -z "${ACME_EMAIL}" ]]; then
  echo "Set ACME_EMAIL, e.g.: ACME_EMAIL=you@example.org"
  exit 1
fi

if [[ -z "${POSTGRES_PASSWORD}" ]]; then
  POSTGRES_PASSWORD="$(openssl rand -hex 24)"
fi
if [[ -z "${JWT_SECRET}" ]]; then
  JWT_SECRET="$(openssl rand -hex 32)"
fi

mkdir -p "$APP_DIR"
cd "$APP_DIR"

if [[ -n "$REPO_URL" ]]; then
  if ! command -v git >/dev/null 2>&1; then
    apt-get update && apt-get install -y git
  fi
  if [[ ! -d .git ]]; then
    git clone "$REPO_URL" .
  else
    git pull
  fi
else
  # If not using a repo URL, assume files already placed in APP_DIR.
  if [[ ! -f docker-compose.yml ]]; then
    echo "docker-compose.yml not found in $APP_DIR. Either set REPO_URL or copy project files there."
    exit 1
  fi
fi

cat > .env <<EOF
DOMAIN=${DOMAIN}
ACME_EMAIL=${ACME_EMAIL}
POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
JWT_SECRET=${JWT_SECRET}
EOF

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker not found. Install Docker first."
  exit 1
fi

# Prefer docker compose plugin, fallback to docker-compose
if docker compose version >/dev/null 2>&1; then
  docker compose up -d --build
else
  if ! command -v docker-compose >/dev/null 2>&1; then
    echo "docker compose plugin not found and docker-compose not installed."
    exit 1
  fi
  docker-compose up -d --build
fi

echo
echo "✅ Scout Inventory is starting."
echo "Open: https://${DOMAIN}"
echo
echo "First-time setup (create admin):"
echo "curl -fsSL https://${DOMAIN}/api/health >/dev/null && echo OK"
echo "curl -X POST https://${DOMAIN}/api/auth/bootstrap -H 'Content-Type: application/json' \\"
echo "  -d '{\"username\":\"admin\",\"password\":\"CHANGE_ME_123\"}'"
echo
echo "Then login in the web UI."
