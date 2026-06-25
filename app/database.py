import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

# 1. URL DE CONEXÃO ATUALIZADA (Lê o ambiente do Docker ou usa a sua nova credencial customizada)
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://meu_usuario_customizado:nova_senha_segura@127.0.0.1:5432/gerenciamento_produtos"
)

# 2. Criação do Engine do SQLAlchemy apontando para a URL correta
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# 3. Gerenciamento de Objetos Nativos do PostgreSQL
def criar_objetos_nativos(connection):
    """Cria Functions, Triggers e Views nativas no PostgreSQL com commit explícito"""
    
    # Criando a Function e Trigger para Histórico de Preços
    connection.execute(text("""
        CREATE OR REPLACE FUNCTION gerenciar_historico_precos()
        RETURNS TRIGGER AS $$
        BEGIN
            IF NEW.preco <> OLD.preco THEN
                INSERT INTO historico_precos (produto_id, preco_antigo, preco_novo, data_alteracao)
                VALUES (OLD.id, OLD.preco, NEW.preco, NOW());
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """))

    connection.execute(text("""
        DROP TRIGGER IF EXISTS tgr_log_preco ON produtos;
    """))
    
    connection.execute(text("""
        CREATE TRIGGER tgr_log_preco
        AFTER UPDATE ON produtos
        FOR EACH ROW
        EXECUTE FUNCTION gerenciar_historico_precos();
    """))

    # Criando a View para Métricas de Estoque
    connection.execute(text("""
        CREATE OR REPLACE VIEW view_produtos_metricas AS
        SELECT 
            COUNT(id) AS total_produtos_ativos,
            COALESCE(SUM(estoque), 0) AS quantidade_total_estoque,
            COALESCE(SUM(preco * estoque), 0.00) AS valor_total_estoque,
            COALESCE(AVG(preco), 0.00) AS preco_medio_produtos
        FROM produtos
        WHERE ativo = TRUE;
    """))
    
    # Garante a persistência estrutural no banco de dados
    connection.commit()


# 4. Injeção de Dependência de Sessão para o FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()