import json
import os
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import boto3
import paho.mqtt.client as mqtt
from dotenv import load_dotenv

load_dotenv()

MQTT_USER = os.getenv("MQTT_USER")
MQTT_PASS = os.getenv("MQTT_PASSWORD")
MINIO_USER = os.getenv("MINIO_ROOT_USER")
MINIO_PASS = os.getenv("MINIO_ROOT_PASSWORD")

firehose = boto3.client("firehose", endpoint_url="http://127.0.0.1:4566", region_name="us-east-1")
lambda_client = boto3.client("lambda", endpoint_url="http://127.0.0.1:4566", region_name="us-east-1")
minio_s3 = boto3.client(
    "s3",
    endpoint_url="http://127.0.0.1:9000",
    aws_access_key_id=MINIO_USER,
    aws_secret_access_key=MINIO_PASS,
    region_name="us-east-1",
)

# Garante que o bucket existe no MinIO
try:
    minio_s3.create_bucket(Bucket="clinsense-raw")
except Exception:
    pass

executor = ThreadPoolExecutor(max_workers=4)

def send_cold(payload_str, data):
    # Envia ao Firehose no LocalStack
    firehose.put_record(
        DeliveryStreamName="clinsense-firehose",
        Record={"Data": (payload_str + "\n").encode("utf-8")},
    )
    # Grava particionado no MinIO (Camada Fria)
    dt = datetime.now(timezone.utc)
    key = f"year={dt.year}/month={dt.month:02d}/day={dt.day:02d}/hour={dt.hour:02d}/{data['patient_id']}_{int(dt.timestamp()*1000)}.json"
    minio_s3.put_object(Bucket="clinsense-raw", Key=key, Body=(payload_str + "\n").encode("utf-8"))

def send_hot(payload_str):
    lambda_client.invoke(
        FunctionName="clinsense_detector",
        InvocationType="Event",
        Payload=payload_str.encode("utf-8"),
    )

def on_message(client, userdata, msg):
    payload_str = msg.payload.decode("utf-8")
    data = json.loads(payload_str)
    # Execução paralela das duas pipelines (Fria e Quente)
    executor.submit(send_cold, payload_str, data)
    executor.submit(send_hot, payload_str)
    print(f"[BRIDGE] Roteado em paralelo: {data['patient_id']} | BPM={data['bpm']} SpO2={data['spo2']}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(MQTT_USER, MQTT_PASS)
client.on_message = on_message
client.connect("127.0.0.1", 1883, 60)
client.subscribe("clinsense/pacientes/+/telemetria")
print("[BRIDGE] Aguardando telemetria MQTT...")
client.loop_forever()
