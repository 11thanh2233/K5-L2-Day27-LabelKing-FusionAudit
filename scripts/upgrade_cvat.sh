#!/usr/bin/env bash
# Upgrade a local CVAT (docker compose, cloned from cvat-ai/cvat) to a release that projects
# 3D cuboids onto calibrated camera images (>= v2.84.0). Backs up the data volumes first.
#
# Usage:  bash upgrade_cvat.sh /path/to/cvat [v2.85.0]
# Rollback: git -C /path/to/cvat checkout <old tag>; restore the .tgz files into the volumes
#           (see the printed commands); CVAT_VERSION=<old tag> docker compose up -d
set -euo pipefail

CVAT_DIR="${1:?give the folder of your CVAT clone (the one with docker-compose.yml)}"
TARGET="${2:-v2.85.0}"
cd "$CVAT_DIR"

docker info >/dev/null 2>&1 || { echo "Docker is not running. Start Docker Desktop and retry."; exit 1; }
[ -f docker-compose.yml ] || { echo "No docker-compose.yml in $CVAT_DIR"; exit 1; }

PROJECT="$(sed -n 's/^name: *//p' docker-compose.yml | head -1)"; PROJECT="${PROJECT:-cvat}"
CURRENT="$(git describe --tags 2>/dev/null || echo unknown)"
echo "CVAT in $CVAT_DIR: $CURRENT -> $TARGET (compose project '$PROJECT')"

# Extra compose files the user already has (low-spec, https...) are kept if present.
FILES=(-f docker-compose.yml)
for extra in docker-compose.override.yml docker-compose.lowspec.yml; do [ -f "$extra" ] && FILES+=(-f "$extra"); done
# cvat/server and cvat/ui are published for linux/amd64 only: Apple Silicon needs emulation.
if [ "$(uname -m)" = "arm64" ] || [ "$(uname -m)" = "aarch64" ]; then
  cat > .amd64.override.yml <<'EOF'
services:
  cvat_server: {platform: linux/amd64}
  cvat_ui: {platform: linux/amd64}
  cvat_worker_annotation: {platform: linux/amd64}
  cvat_worker_chunks: {platform: linux/amd64}
  cvat_worker_consensus: {platform: linux/amd64}
  cvat_worker_export: {platform: linux/amd64}
  cvat_worker_import: {platform: linux/amd64}
  cvat_worker_quality_reports: {platform: linux/amd64}
  cvat_worker_utils: {platform: linux/amd64}
  cvat_worker_webhooks: {platform: linux/amd64}
EOF
  FILES+=(-f .amd64.override.yml)
fi

echo "1/4 Stopping CVAT and backing up volumes"
docker compose "${FILES[@]}" stop
BACKUP="$HOME/cvat-backups/$(date +%Y-%m-%d)-$CURRENT"; mkdir -p "$BACKUP"
for vol in db data keys; do
  docker volume inspect "${PROJECT}_cvat_${vol}" >/dev/null 2>&1 || continue
  docker run --rm -v "${PROJECT}_cvat_${vol}:/v:ro" -v "$BACKUP:/b" alpine tar czf "/b/cvat_${vol}.tgz" -C /v .
done
ls -lh "$BACKUP"

echo "2/4 Switching the source to $TARGET"
git stash push --include-untracked -m "before-$TARGET" >/dev/null 2>&1 || true
git fetch --depth 1 origin tag "$TARGET"
git checkout -q "$TARGET"
git stash pop >/dev/null 2>&1 || true   # restores your own extra compose files

echo "3/4 Pulling images (several GB, takes a while)"
export CVAT_VERSION="$TARGET"
docker compose "${FILES[@]}" pull
docker compose "${FILES[@]}" up -d   # the server applies DB migrations on start

echo "4/4 Waiting for the server"
for _ in $(seq 1 60); do
  VERSION="$(curl -s http://localhost:8080/api/server/about | python3 -c 'import json,sys;print(json.load(sys.stdin)["version"])' 2>/dev/null || true)"
  [ -n "$VERSION" ] && break; sleep 5
done
echo "Server reports version: ${VERSION:-not reachable yet (check: docker compose logs cvat_server)}"
echo "Backup: $BACKUP"
echo "Restore a volume if needed:"
echo "  docker run --rm -v ${PROJECT}_cvat_db:/v -v $BACKUP:/b alpine sh -c 'rm -rf /v/* && tar xzf /b/cvat_db.tgz -C /v'"
