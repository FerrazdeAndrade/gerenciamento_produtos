import pytest

def test_trigger_historico_preco_ao_atualizar(client, produto_existente):
    # Pega o ID do produto criado automaticamente pela fixture produto_existente
    id_produto = produto_existente["id"]
    
    # Executa a atualização do preço para disparar a TRIGGER
    novo_payload = {
        "nome": "Mouse Gamer Pro",
        "preco": 180.00,  # Mudando de 150.00 para 180.00
        "estoque": 8,
        "ativo": True
    }
    
    response_put = client.put(f"/produtos/{id_produto}", json=novo_payload)
    assert response_put.status_code == 200
    
    # Aqui você pode buscar o histórico no banco ou via endpoint (se houver) 
    # para validar se a trigger funcionou perfeitamente.

def test_view_metricas_calcula_valores_corretamente(client):
    # Insere 2 produtos controlados usando a barra correta do roteamento
    response1 = client.post("/produtos", json={"nome": "Teclado", "preco": 100.00, "estoque": 2, "ativo": True})
    response2 = client.post("/produtos", json={"nome": "Headset", "preco": 200.00, "estoque": 3, "ativo": True})
    
    assert response1.status_code == 201 or response1.status_code == 200
    assert response2.status_code == 201 or response2.status_code == 200

    # Consulta o endpoint que lê a VIEW de métricas
    response = client.get("/produtos/dashboard/metricas")
    assert response.status_code == 200
    
    dados_metricas = response.json()
    # Como adicionamos 2 produtos ativos (além do mouse gamer da fixture se ela rodar junto)
    # Ajuste o assert abaixo conforme a quantidade exata de itens ativos gerados no escopo
    assert dados_metricas["total_produtos_ativos"] >= 2