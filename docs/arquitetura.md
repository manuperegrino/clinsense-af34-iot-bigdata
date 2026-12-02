# Arquitetura ClinSense — Tupla <Mauá, VivaMax, P194>

## 1. Visão Geral (Caminho B — LocalStack + MinIO)
O pipeline simula o monitoramento contínuo de 10 pulseiras hospitalares (`P001` a `P009` e o paciente anômalo `P194`) para a clínica **VivaMax** (unidade **Mauá**).

## 2. Fluxo de Dados
1. **Ingestão IoT (`src/simulador.py` + Mosquitto):** Publica telemetria JSON a cada 5 segundos no tópico `clinsense/pacientes/<patient_id>/telemetria` com autenticação obrigatória (`allow_anonymous false`).
2. **Roteamento Paralelo (`src/bridge.py`):** Consome o broker MQTT e bifurca cada leitura em paralelo:
   - **Caminho Quente (Tempo Real):** Invoca a função Lambda `clinsense_detector` (`src/detector.py`) no LocalStack. Se `bpm > 120` ou `spo2 < 92`, grava o alerta na tabela DynamoDB `clinsense-alertas` e publica notificação no tópico SNS `clinsense-plantao-urgente`.
   - **Caminho Frio (Data Lake):** Envia o evento ao Kinesis Data Firehose (`clinsense-firehose`), que persiste os registros brutos no bucket S3 `clinsense-raw` hospedado no MinIO (`127.0.0.1:9000`).

## 3. Segurança e Governança
- Nenhuma credencial ou senha real é versionada no repositório (`.env` e `passwd` bloqueados no `.gitignore`).
- Toda a infraestrutura é declarada como código em `terraform/main.tf`.
