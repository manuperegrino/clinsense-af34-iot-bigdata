# ADR-001: Escolha do Caminho B (LocalStack + Docker) e Arquitetura Streaming JSON + NoSQL Quente

## Contexto
A ClinSense Fisio Center (unidade Mauá) necessita telemonitorar 40 pacientes crônicos (10 simulados no laboratório) com latência inferior a 30 segundos para alertas críticos e retenção histórica de 24 meses para auditoria clínica, operando sob orçamento restrito.

## Decisão
Adotamos o **Caminho B (LocalStack + Docker Compose + MinIO + Mosquitto + DuckDB)** com pipeline dual-tier paralela: buffer gerenciado (Firehose) gravando JSON cru particionado (`year/month/day/hour`) no object store frio e Lambda alimentando o DynamoDB quente com TTL, descartando clusters Apache Kafka (MSK) e conversão prévia para Parquet.

## Consequências
1. **Custo e risco financeiro:** O Caminho B elimina qualquer risco de cobrança inesperada em cartão de crédito ou excedente de infraestrutura durante os testes e desenvolvimento.
2. **Ausência de Free Tier em KDS e Timestream:** Serviços gerenciados como Amazon Kinesis Data Streams (KDS) e Amazon Timestream não possuem camada gratuita permanente na AWS, gerando custo contínuo por hora de *shard* ou ingestão; o uso de Firehose + DynamoDB + S3/MinIO no LocalStack reproduz a arquitetura cloud-native fielmente sem custo.
3. **Lock-in cloud:** A descontinuação do Google Cloud IoT Core em 2023 evidenciou o risco de acoplamento a brokers proprietários de nuvem. O uso do padrão aberto MQTT (Mosquitto) desacoplado por uma bridge Python mitiga o *vendor lock-in* e garante portabilidade imediata entre nuvens ou infraestrutura local.
4. **Adequação às limitações:** Embora o JSON cru ocupe mais espaço em disco que o formato colunar Parquet e o Firehose não ofereça *replay* no barramento, o volume de 40 pulseiras publicando a cada 5 segundos (~21 milhões de registros/mês, < 3 GB/mês) é facilmente consultado com baixa latência pelo DuckDB (`read_json_auto` com *partition projection*), atendendo integralmente aos requisitos clínicos e analíticos.
