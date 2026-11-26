import json
import os
import random
import time
from datetime import datetime, timezone
import paho.mqtt.client as mqtt
from dotenv import load_dotenv

load_dotenv()

PACIENTE_ANOMALO = "P194"
PACIENTES = [f"P00{i}" for i in range(1, 10)] + [PACIENTE_ANOMALO]

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(os.getenv("MQTT_USER"), os.getenv("MQTT_PASSWORD"))
client.connect("127.0.0.1", 1883, 60)
client.loop_start()

inicio = time.time()
print(f"[SIMULADOR] Iniciando 10 pulseiras. Anomalia em {PACIENTE_ANOMALO} entre t=120s e t=300s.")

while True:
    elapsed = time.time() - inicio
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for pid in PACIENTES:
        # Após t=120s por 3 minutos (até 300s), P194 entra em estado crítico
        if pid == PACIENTE_ANOMALO and 120 <= elapsed <= 300:
            bpm = random.randint(128, 145)
            spo2 = random.randint(86, 90)
        else:
            bpm = int(random.gauss(75, 8))
            spo2 = max(90, int(random.gauss(97, 2)))

        payload = {"patient_id": pid, "ts": ts, "bpm": bpm, "spo2": spo2}
        topico = f"clinsense/pacientes/{pid}/telemetria"
        client.publish(topico, json.dumps(payload))

    print(f"[t={int(elapsed)}s] Lote publicado (10 pulseiras).")
    time.sleep(5)
