import pytest

from comanda_link.domain.estoque.estoque import Estoque, EstoqueError
from comanda_link.domain.estoque.ingrediente import Ingrediente

#VERIFICA SE O SISTEMA SOMA CORRETAMENTE QUANTIDADES DIFERENTES DO MESMO INGREDIENTE.
def test_adicionar_soma_o_mesmo_ingrediente():
    estoque = Estoque(capacidade=100)
    estoque.adicionar_ingrediente(Ingrediente("Tomate", 10))
    estoque.adicionar_ingrediente(Ingrediente("tomate", 5))
    assert estoque.verificar_quantidade("TOMATE") == 15

#VERIFICA SE O SISTEMA PERMITE ADICIONAR INGREDIENTES ALÉM DO LIMITE DA CAPACIDADE DO ESTOQUE.
def test_adicionar_alem_da_capacidade():
    estoque = Estoque(capacidade=10)
    with pytest.raises(EstoqueError):
        estoque.adicionar_ingrediente(Ingrediente("Arroz", 11))

#VERIFICA SE O SISTEMA PERMITE REMOVER MAIS INGREDIENTES DO QUE EXISTE DELE MESMO NO ESTOQUE. 
def test_remover_mais_do_que_existe():
    estoque = Estoque(capacidade=10)
    estoque.adicionar_ingrediente(Ingrediente("Arroz", 5))
    with pytest.raises(EstoqueError):
        estoque.remover_ingrediente("Arroz", 6)
    assert estoque.verificar_quantidade("Arroz") == 5