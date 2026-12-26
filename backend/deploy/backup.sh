#!/bin/sh
set -eu
umask 077
cd "$(dirname "$0")/.."
dest="${BACKUP_DIR:?Set a private backup directory}"
mkdir -p "$dest"
stamp=$(date -u +%Y%m%dT%H%M%SZ)
tmp=$(mktemp -d "$dest/.backup.XXXXXX")
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
docker compose exec -T db pg_dump -U arghavan -Fc arghavan > "$tmp/database.dump"
docker compose exec -T web tar -C /app -czf - media > "$tmp/media.tar.gz"
test -s "$tmp/database.dump"
test -s "$tmp/media.tar.gz"
mv "$tmp" "$dest/$stamp"
printf '%s\n' "$dest/$stamp"
