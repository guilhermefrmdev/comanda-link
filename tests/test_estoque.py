import pytest

from comanda_link.domain.estoque.estoque import Estoque, EstoqueError
from comanda_link.domain.estoque.ingrediente import Ingrediente

#VERIFICA SE O SISTEMA SOMA CORRETAMENTE QUANTIDADES DIFERENTES DO MESMO INGREDIENTE.
def test_adicionar_soma_o_mesmo_ingrediente():
    estoque = Estoque(capacidade=100)
    estoque.adicionar_ingrediente(Ingrediente(1, "Tomate", 2.50, 10))
    estoque.adicionar_ingrediente(Ingrediente(1, "tomate", 2.50, 5))
    assert estoque.verificar_quantidade("TOMATE") == 15

#VERIFICA SE O SISTEMA PERMITE ADICIONAR INGREDIENTES ALÉM DO LIMITE DA CAPACIDADE DO ESTOQUE.
def test_adicionar_alem_da_capacidade():
    estoque = Estoque(capacidade=10)
    with pytest.raises(EstoqueError):
        estoque.adicionar_ingrediente(Ingrediente(2, "Arroz", 5.00, 11))

#VERIFICA SE O SISTEMA PERMITE REMOVER MAIS INGREDIENTES DO QUE EXISTE DELE MESMO NO ESTOQUE. 
def test_remover_mais_do_que_existe():
    estoque = Estoque(capacidade=10)
    estoque.adicionar_ingrediente(Ingrediente(2, "Arroz", 5.00, 5))
    with pytest.raises(EstoqueError):
        estoque.remover_ingrediente("Arroz", 6)
    assert estoque.verificar_quantidade("Arroz") == 5

def test_listar_ingredientes_preserva_atributos():
    estoque = Estoque(capacidade=50)
    estoque.adicionar_ingrediente(Ingrediente(1, "Tomate", 2.50, 10))
    ingredientes = estoque.listar_ingredientes()
    assert len(ingredientes) == 1
    assert ingredientes[0].id == 1
    assert ingredientes[0].nome == "Tomate"
    assert ingredientes[0].valor_unit == 2.50
    assert ingredientes[0].quantidade == 10

def test_remover_toda_quantidade_remove_do_estoque():
    estoque = Estoque(capacidade=50)
    estoque.adicionar_ingrediente(Ingrediente(1, "Tomate", 2.50, 10))
    estoque.remover_ingrediente("Tomate", 10)
    assert estoque.verificar_quantidade("Tomate") == 0
    assert estoque.listar_ingredientes() == []