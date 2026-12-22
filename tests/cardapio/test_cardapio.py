import pytest

from comanda_link.domain.cardapio.cardapio import Cardapio
from comanda_link.domain.cardapio.item import Item
from comanda_link.domain.estoque.ingrediente import Ingrediente
from comanda_link.enums.tipos_item import TiposItem

@pytest.fixture
def cardapio():
    cardapio = Cardapio()
    cardapio.limparCardapio()
    cardapio.adicionarItem(Item("Baião", 20.00, "Arroz com feijão misturado", TiposItem.PRATO, [Ingrediente(1, "Arroz", 3, 2), Ingrediente(2, "Feijão", 1, 4)]))
    cardapio.adicionarItem(Item("Batata Frita", 15.00, "Batatas em tiras fritas", TiposItem.PRATO, [Ingrediente(1, "Batata", 3, 2)]))

    return cardapio

def test_instanciacao_cardapio(cardapio):
    assert str(cardapio.lista_de_itens[0]) == "self.id=1 | self.nome='Baião' | self.descricao='Arroz com feijão misturado' | self.preco=20.0 | TiposItem.PRATO | ['Arroz', 'Feijão']"
    assert str(cardapio.lista_de_itens[1]) == "self.id=2 | self.nome='Batata Frita' | self.descricao='Batatas em tiras fritas' | self.preco=15.0 | TiposItem.PRATO | ['Batata']"

def test_adicionar_item_sem_ser_instancia_de_item_deve_dar_erro(cardapio):
    with pytest.raises(TypeError):
        cardapio.adicionarItem("Item1")

def test_adicionar_item_com_mesmo_id(cardapio):
    with pytest.raises(ValueError):
        cardapio.adicionarItem(Item("Arroz", 30.00, "Arroz", TiposItem.PRATO, [Ingrediente(1, "Arroz", 3, 2)], 1))

def test_deletar_item_id_nao_int(cardapio):
    with pytest.raises(TypeError):
        cardapio.deletarItem("1")

def test_deletar_item_id_nao_existe(cardapio):
    with pytest.raises(ValueError):
        cardapio.deletarItem(20)

def test_deletar_item(cardapio):
    cardapio.deletarItem(1)
    assert str(cardapio.lista_de_itens[0]) != "self.id=1 | self.nome='Baião' | self.descricao='Arroz com feijão misturado' | self.preco=20.0 | TiposItem.PRATO"

def test_atualizar_item_id_nao_int(cardapio):
    with pytest.raises(TypeError):
        cardapio.atualizarItem("1", Item("Baião", 10.00, "Arroz com feijão misturado", TiposItem.PRATO, [Ingrediente(1, "Arroz", 3, 2), Ingrediente(2, "Feijão", 1, 4)]))

def test_atualizar_item_item_nao_instancia_de_item(cardapio):
    with pytest.raises(TypeError):
        cardapio.atualizarItem(1, "item 1")

def test_atualizar_item_id_nao_existe(cardapio):
    with pytest.raises(ValueError):
        cardapio.atualizarItem(20, Item("Baião", 10.00, "Arroz com feijão misturado", TiposItem.PRATO, [Ingrediente(1, "Arroz", 3, 2), Ingrediente(2, "Feijão", 1, 4)]))

def test_atualizar_item(cardapio):
    cardapio.atualizarItem(1, Item("Baião", 10.00, "Arroz com feijão misturado", TiposItem.PRATO, [Ingrediente(1, "Arroz", 3, 2), Ingrediente(2, "Feijão", 1, 4)]))
    assert str(cardapio.lista_de_itens[0]) == "self.id=1 | self.nome='Baião' | self.descricao='Arroz com feijão misturado' | self.preco=10.0 | TiposItem.PRATO | ['Arroz', 'Feijão']"