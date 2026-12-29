import pytest
from comanda_link.domain.cardapio.item import Item
from comanda_link.domain.estoque.ingrediente import Ingrediente
from comanda_link.enums.tipos_item import TiposItem

@pytest.fixture
def item():
    return Item("Baião", 20.00, "Arroz com feijão misturado", TiposItem.PRATO, [Ingrediente(1, "Arroz", 3, 2), Ingrediente(2, "Feijão", 1, 4)], 1)

def test_instanciacao_do_item(item):
    assert item.id == 1
    assert item.nome == "Baião"
    assert item.descricao == "Arroz com feijão misturado"
    assert item.preco == 20.00
    assert item.tipo == TiposItem.PRATO
    assert item.ingredientes[0].nome == "Arroz"
    assert item.ingredientes[1].nome == "Feijão"

# Testes nome
def test_nome_deve_ser_string(item):
    with pytest.raises(TypeError):
        item.nome = 1

    assert item.nome == "Baião"

def test_nome_deve_ser_não_vazio(item):
    with pytest.raises(ValueError):
        item.nome = ""

    assert item.nome == "Baião"

# Testes descrição
def test_descricao_deve_ser_string(item):
    with pytest.raises(TypeError):
        item.descricao = 1

    assert item.descricao == "Arroz com feijão misturado"

def test_descricao_deve_ser_não_vazio(item):
    with pytest.raises(ValueError):
        item.descricao = ""

    assert item.descricao == "Arroz com feijão misturado"

# Testes preço
def test_preco_deve_ser_float(item):
    with pytest.raises(TypeError):
        item.preco = "12"

    assert item.preco == 20.00

def test_preco_nao_pode_ser_zero(item):
    with pytest.raises(ValueError):
        item.preco = 0.00

    assert item.preco == 20.00

# Testes tipos
def test_tipo_deve_ser_instancia_de_TiposItem(item):
    with pytest.raises(TypeError):
        item.tipo = "PRATO"

# Teste Ingredientes
def test_lista_de_ingredientes_nao_pode_ser_vazia(item):
    with pytest.raises(ValueError):
        item.ingredientes = []

def test_lista_de_ingredientes_deve_conter_instancias_de_Ingrediente(item):
    with pytest.raises(ValueError):
        item.ingredientes = ["Arroz"]

def test_ingredientes_deve_ser_uma_lista(item):
    with pytest.raises(ValueError):
        item.ingredientes = "Arroz"