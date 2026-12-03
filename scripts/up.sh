#!/usr/bin/env bash
set -euo pipefail

if [ ! -f .env ]; then
  echo "[ERRO] Arquivo .env nao encontrado. Copie .env.example para .env antes de iniciar."
  exit 1
fi

set -a
source .env
set +a

mkdir -p mosquitto/config
docker run --rm -v "$(pwd)/mosquitto/config:/mosquitto/config" eclipse-mosquitto:2.0 \
  mosquitto_passwd -b -c /mosquitto/config/passwd "${MQTT_USER}" "${MQTT_PASSWORD}"

docker compose up -d
echo "[OK] Containers LocalStack, Mosquitto e MinIO iniciados."
