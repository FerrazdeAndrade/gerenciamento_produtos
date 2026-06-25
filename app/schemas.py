from pydantic import BaseModel, Field, field_validator
from typing import Optional

class ProdutoBase(BaseModel):
    nome: str = Field(..., min_length=1, examples=["Teclado Mecânico"])
    preco: float = Field(..., gt=0, examples=[250.50])
    estoque: Optional[int] = Field(default=0, ge=0)
    ativo: Optional[bool] = Field(default=True)

    @field_validator('nome')
    def nome_nao_pode_ser_vazio(cls, v):
        if not v.strip():
            raise ValueError('O nome do produto não pode ser apenas espaços em branco.')
        return v.strip()

class ProdutoCreate(ProdutoBase):
    pass

class ProdutoUpdate(ProdutoBase):
    nome: Optional[str] = Field(None, min_length=1)
    preco: Optional[float] = Field(None, gt=0)

class ProdutoResponse(ProdutoBase):
    id: int

    class Config:
        from_attributes = True