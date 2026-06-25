FROM python:3.12-alpine

WORKDIR /app

# Instala dependências do sistema necessárias para compilar o psycopg2 (driver do Postgres)
RUN apk add --no-cache gcc musl-dev postgresql-dev libffi-dev

# Copia os arquivos de requisitos e instala os pacotes do Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante do código da sua aplicação
COPY . .

# Comando para rodar a aplicação usando o Uvicorn dentro do container Linux
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]