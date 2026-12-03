#!/usr/bin/env bash
set -euo pipefail

docker compose down -v
rm -f mosquitto/config/passwd
echo "[OK] Ambiente encerrado e volumes limpos."
