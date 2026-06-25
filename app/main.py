from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List
from app.database import engine, Base, get_db, criar_objetos_nativos
from app.models import Produto
from app.schemas import ProdutoCreate, ProdutoResponse, ProdutoUpdate

# Cria as tabelas estruturais no banco de dados
Base.metadata.create_all(bind=engine)

# Injeta os objetos nativos (Functions, Triggers, Views)
with engine.begin() as conn:
    criar_objetos_nativos(conn)

app = FastAPI(title="API de Gerenciamento de Produtos - E-Commerce", version="1.2.0")


# 1. CADASTRAR PRODUTO (POST)
@app.post("/produtos", response_model=ProdutoResponse, status_code=status.HTTP_201_CREATED)
def criar_produto(produto: ProdutoCreate, db: Session = Depends(get_db)):
    db_produto = Produto(**produto.model_dump())
    db.add(db_produto)
    db.commit()
    db.refresh(db_produto)
    return db_produto


# 2. LISTAR TODOS OS PRODUTOS (GET)
@app.get("/produtos", response_model=List[ProdutoResponse], status_code=status.HTTP_200_OK)
def listar_produtos(db: Session = Depends(get_db)):
    return db.query(Produto).all()


# 3. BUSCAR PRODUTO POR ID (GET por ID)
@app.get("/produtos/{id}", response_model=ProdutoResponse, status_code=status.HTTP_200_OK)
def obter_produto(id: int, db: Session = Depends(get_db)):
    db_produto = db.query(Produto).filter(Produto.id == id).first()
    if not db_produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return db_produto


# 4. ATUALIZAR PRODUTO (PUT) -> ESSA ROTA RESOLVE O SEU BUG DO 404!
@app.put("/produtos/{id}", response_model=ProdutoResponse, status_code=status.HTTP_200_OK)
def atualizar_produto(id: int, produto_update: ProdutoUpdate, db: Session = Depends(get_db)):
    db_produto = db.query(Produto).filter(Produto.id == id).first()
    if not db_produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    
    # Atualiza dinamicamente os campos enviados no payload
    for chave, valor in produto_update.model_dump(exclude_unset=True).items():
        setattr(db_produto, chave, valor)
        
    db.commit()
    db.refresh(db_produto)
    return db_produto


# 5. REMOVER PRODUTO (DELETE)
@app.delete("/produtos/{id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_produto(id: int, db: Session = Depends(get_db)):
    db_produto = db.query(Produto).filter(Produto.id == id).first()
    if not db_produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    db.delete(db_produto)
    db.commit()
    return None


# 6. ENDPOINT DA VIEW (DASHBOARD)
@app.get("/produtos/dashboard/metricas", status_code=status.HTTP_200_OK)
def obter_metricas_dashboard(db: Session = Depends(get_db)):
    resultado = db.execute(text("SELECT * FROM view_produtos_metricas")).mappings().first()
    if not resultado:
        return {
            "total_produtos_ativos": 0, 
            "quantidade_total_estoque": 0, 
            "valor_total_estoque": 0.0, 
            "preco_medio_produtos": 0.0
        }
    return dict(resultado)