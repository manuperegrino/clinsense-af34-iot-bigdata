import json
import os
import time
import boto3

ENDPOINT = os.environ.get("AWS_ENDPOINT_URL", "http://127.0.0.1:4566")
dynamodb = boto3.resource("dynamodb", endpoint_url=ENDPOINT, region_name="us-east-1")
sns = boto3.client("sns", endpoint_url=ENDPOINT, region_name="us-east-1")

TABLE_QUENTE = dynamodb.Table("clinsense_quente")
TABLE_ALERTAS = dynamodb.Table("clinsense_alertas")
SNS_ARN = os.environ.get("SNS_TOPIC_ARN", "arn:aws:sns:us-east-1:000000000000:clinsense-alertas")

BPM_MAX = 120  # Para o screencast de 90s, altere este valor (ex: para 110) e salve!
BPM_MIN = 50
SPO2_MIN = 92

def handler(event, context):
    now = int(time.time())
    patient_id = event["patient_id"]
    bpm = int(event["bpm"])
    spo2 = int(event["spo2"])
    ts = event["ts"]

    # 1. Grava na camada quente (TTL = 24h)
    TABLE_QUENTE.put_item(Item={
        "patient_id": patient_id,
        "ts": ts,
        "bpm": bpm,
        "spo2": spo2,
        "ttl": now + 86400
    })

    # 2. Verifica regra de alerta clínico
    if bpm > BPM_MAX or bpm < BPM_MIN or spo2 < SPO2_MIN:
        msg = f"ALERTA CRITICO [{patient_id}] em {ts}: BPM={bpm}, SpO2={spo2}%"
        print(msg)

        sns.publish(TopicArn=SNS_ARN, Subject=f"Alerta ClinSense - {patient_id}", Message=msg)
        TABLE_ALERTAS.put_item(Item={
            "patient_id": patient_id,
            "ts": ts,
            "bpm": bpm,
            "spo2": spo2,
            "motivo": msg,
            "ttl": now + (30 * 86400)
        })

    return {"statusCode": 200, "patient_id": patient_id}
