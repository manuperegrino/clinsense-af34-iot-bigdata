# ClinSense IoT & Big Data — AF34

Projeto da disciplina de IoT e Big Data implementando telemetria hospitalar em tempo real e Data Lake local (**Caminho B**: Docker Compose + Mosquitto + LocalStack + MinIO + Terraform).

- **Tupla Atribuída:** `<Mauá, VivaMax, P194>`
- **Integrantes:**
  - Manuela Peregrino Ribeiro (RA: 8202194)
  - Fernanda Santos (RA: 8207464)
  - Gustavo Oliveira Paiva (RA: 8202302)
  - Gabriel Jacomel Barazoli (RA: 8204615)
  - Tainá De Souza Sapucaia (RA: 8176676)
## Como Executar Localmente

1. **Configurar variáveis de ambiente:**

    cp .env.example .env

2. **Subir os containers (LocalStack, Mosquitto e MinIO):**

    chmod +x scripts/up.sh scripts/down.sh
    ./scripts/up.sh

3. **Empacotar a Lambda e aplicar o Terraform:**

    cd src && zip detector.zip detector.py && cd ..
    cd terraform && terraform init && terraform apply -auto-approve && cd ..

4. **Executar o Bridge e o Simulador (em dois terminais distintos):**

    pip install -r requirements.txt
    python3 src/bridge.py
    python3 src/simulador.py

5. **Encerrar o ambiente:**

    ./scripts/down.sh


## Log imutável para replay

Caso a regra clínica de detecção de anomalias seja alterada futuramente e exija o reprocessamento dos últimos 6 meses de telemetria, o **Object Store (MinIO / bucket `clinsense-raw`)** desempenha o papel de log imutável para *replay*. O DynamoDB Streams não atende a esse requisito porque retém o histórico de alterações por apenas **24 horas** (além de os registros da tabela `clinsense_quente` expirarem via TTL em 24h), enquanto o MinIO preserva 100% dos eventos JSON brutos particionados temporalmente por 24 meses.

## Nota de Autoria e Uso de IA

Utilizamos o Google Gemini como apoio para geração de scripts de validação (`boto3`), estruturação da matriz comparativa de ingestão e revisão jurídica da LGPD (Art. 11 e Art. 12); toda a implementação do código (`simulador.py`, `bridge.py`, `detector.py`), infraestrutura Docker/Terraform e personalização da tupla (Mauá, VivaMax, P194) foram executadas e validadas manualmente pelo grupo.
