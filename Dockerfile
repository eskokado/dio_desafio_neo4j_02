FROM python:3.11-slim

WORKDIR /app

# Dependências do sistema que podem ser úteis (certifi, tzdata)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl ca-certificates tzdata \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copia código e cypher (não copia dados nem .env)
COPY src ./src
COPY cypher ./cypher
COPY .env.example ./.env.example

# Padrão: executa ingestão do MVP
CMD ["python", "-m", "src.main"]