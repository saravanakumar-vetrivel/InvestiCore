# MysteryAI — AI-Powered Crime Investigation & Evidence Analysis Platform

## Local vs AWS Separation

| Component | Local (`docker-compose.local.yml` + `.env.local`) | AWS (`docker-compose.aws.yml` + `.env.aws`) |
| :--- | :--- | :--- |
| **Database** | Neon PostgreSQL (`postgresql+psycopg://`) | Amazon RDS PostgreSQL (`postgresql+psycopg://`) |
| **Cache / Locks** | Local Docker `redis:7-alpine` | Amazon ElastiCache for Redis/Valkey (`rediss://`) |
| **Video & Voice Media** | Local Docker Volume (`/app/uploads`) | Amazon S3 (`STORAGE_BACKEND=s3`) with Presigned URLs |
| **Messaging** | Apache Kafka KRaft | Apache Kafka KRaft |
| **AI Pipeline** | Parallel LangGraph + `gemini-3.5-flash-lite` | Parallel LangGraph + `gemini-3.5-flash-lite` |

## 1. Run Locally (Neon + Local Redis + Local Media Volume)

```bash
# Edit .env.local with your Neon DATABASE_URL (postgresql+psycopg://) and GOOGLE_API_KEY
docker compose -f docker-compose.local.yml --env-file .env.local up -d --build
docker compose -f docker-compose.local.yml ps
```

Open **http://localhost**.

## 2. Deploy on AWS EC2 (RDS + ElastiCache + S3)

1. Provision in the same VPC:
   - **Amazon RDS PostgreSQL 16** (allow TCP `5432` from EC2 Security Group)
   - **Amazon ElastiCache Redis/Valkey** (allow TCP `6379` from EC2 Security Group)
   - **Amazon S3 Bucket** (private, block public access) + attach an **EC2 IAM Role** with `s3:PutObject` and `s3:GetObject`
2. Populate `.env.aws` with RDS `DATABASE_URL`, ElastiCache `REDIS_URL`, `S3_BUCKET_NAME`, `AWS_REGION`, and `GOOGLE_API_KEY`.
3. Launch on EC2:
   ```bash
   docker compose -f docker-compose.aws.yml --env-file .env.aws up -d --build
   ```
