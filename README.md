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
