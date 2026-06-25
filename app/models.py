from sqlalchemy import Column, Integer, String, Numeric, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base

class Produto(Base):
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    preco = Column(Numeric(10, 2), nullable=False)
    estoque = Column(Integer, default=0)
    ativo = Column(Boolean, default=True)

# INCREMENTO: Tabela que guardará o histórico gerado pela Trigger
class HistoricoPreco(Base):
    __tablename__ = "historico_precos"

    id = Column(Integer, primary_key=True, index=True)
    produto_id = Column(Integer, nullable=False)
    preco_antigo = Column(Numeric(10, 2), nullable=False)
    preco_novo = Column(Numeric(10, 2), nullable=False)
    data_alteracao = Column(DateTime, server_default=func.now())