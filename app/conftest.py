import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text  # Importado text para rodar comandos SQL nativos
from sqlalchemy.orm import sessionmaker

# Altera a string de conexão para apontar explicitamente para o container de testes
TEST_DATABASE_URL = "postgresql://postgres:password@localhost:5437/ecommerce_test"

os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from app.database import Base, get_db
from app.main import app

engine_test = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)

@pytest.fixture(scope="function")
def client():
    # CORREÇÃO NO SETUP: Derruba a View primeiro para liberar o DROP TABLE do SQLAlchemy
    with engine_test.begin() as conn:
        conn.execute(text("DROP VIEW IF EXISTS view_produtos_metricas CASCADE;"))
    
    # Agora o SQLAlchemy consegue limpar e recriar as tabelas sem erros de restrição
    Base.metadata.drop_all(bind=engine_test)
    Base.metadata.create_all(bind=engine_test)
    
    # Recria as Functions, Triggers e Views nativas no banco de testes limpo
    from app.database import criar_objetos_nativos
    with engine_test.begin() as conn:
        criar_objetos_nativos(conn)
        
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()
            
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
        
    # CORREÇÃO NO TEARDOWN: Remove a View no final para não travar a próxima execução do Pytest
    with engine_test.begin() as conn:
        conn.execute(text("DROP VIEW IF EXISTS view_produtos_metricas CASCADE;"))
        
    Base.metadata.drop_all(bind=engine_test)
    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def produto_existente(client):
    payload = {"nome": "Mouse Gamer", "preco": 150.00, "estoque": 10, "ativo": True}
    resposta = client.post("/produtos", json=payload)
    return resposta.json()