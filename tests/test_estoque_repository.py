import pytest
from comanda_link.repositories.estoqueRepository import EstoqueRepository

#CRIA UM REPOSITÓRIO TEMPORÁRIO, SÓ NA MEMÓRIA.
@pytest.fixture
def repo():
    return EstoqueRepository(":memory:") #type: ignore

#TESTA SALVAR E BUSCAR UM INGREDIENTE.
def test_salvar_e_buscar(repo):
    repo.salvar("Farinha", 10.0)
    assert repo.buscar("Farinha") == 10.0

#TESTA ATUALIZAR A QUANTIDADE DE UM INGREDIENTE JÁ SALVO.
def test_atualizar_quantidade(repo):
    repo.salvar("Farinha", 10.0)
    repo.salvar("Farinha", 4.0)
    assert repo.buscar("Farinha") == 4.0
    assert len(repo.listar()) == 1

#TESTA QUANTIDADE NEGATIVA.
def test_quantidade_negativa_levanta_erro(repo):
    with pytest.raises(ValueError):
        repo.salvar("Farinha", -1)

#TESTA BUSCAR UM INGREDIENTE QUE NÃO EXISTE.
def test_buscar_inexistente(repo):
    assert repo.buscar("Sal") is None

#TESTA LISTAR E REMOVER.
def test_listar_e_remover(repo):
    repo.salvar("Farinha", 10.0)
    repo.salvar("Tomate", 5.0)
    assert repo.listar() == {"Farinha": 10.0, "Tomate": 5.0}
    assert repo.remover("Farinha") is True
    assert repo.remover("Farinha") is False
    assert len(repo.listar()) == 1