# API de Gerenciamento de Produtos - Catálogo E-Commerce

API construída com **FastAPI**, persistência em **PostgreSQL** via **SQLAlchemy ORM**, e suíte completa de testes automatizados orquestrada com **Pytest** e **Docker**.

---

## 🚀 Como subir o ambiente de desenvolvimento e testes

### 1. Inicializando os Bancos de Dados via Docker Compose
Certifique-se de estar na raiz do diretório onde está o arquivo `docker-compose.yml` e execute:
```bash
docker-compose up -d

Para validar se os containers estão totalmente funcionais e saudáveis, utilize:

Bash
docker compose ps
2. Rodando a Aplicação Localmente
Instale as dependências listadas:

Bash
pip install -r requirements.txt
Inicie o servidor de desenvolvimento do Uvicorn na porta 8005:

Bash
uvicorn app.main:app --host 0.0.0.0 --port 8005 --reload
Acesse a documentação interativaSwagger em: http://localhost:8005/docs

🧪 Executando os Testes Automatizados
O comando abaixo configura o ambiente, aciona de forma explícita o banco de testes dedicado e exibe as métricas de cobertura de código:

Bash
pytest --cov=app -v

Acesso à API (Swagger): http://localhost:8005/docs

Acesso ao pgAdmin: http://localhost:8080

E-mail de Login: admin@admin.com

Senha do Painel: admin123

Ao cadastrar o servidor dentro do pgAdmin:

Host name/address: db_dev

Port: 5432

Maintenance database
Prudutos - Dev

Username: postgres

Password: admin123


