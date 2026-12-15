import pytest
from comanda_link.domain.pedido.pedido import Pedido
from comanda_link.domain.pedido.pedidoDelivery import PedidoDelivery
from comanda_link.domain.pedido.itemPedido import ItemPedido
from comanda_link.domain.pedido.statusPedidoEnum import StatusPedido

#CRIA UM PEDIDO FICTÍCIO COM DOIS ITENS.
@pytest.fixture
def pedido():
    p = Pedido(1)
    p.adicionar_item(ItemPedido("Pizza", 2, 30.0))
    p.adicionar_item(ItemPedido("Suco", 1, 8.0))
    return p

#TESTA O SUBTOTAL DO ITEM.
def test_subtotal_item():
    assert ItemPedido("Pizza", 2, 30.0).subtotal() == 60.0

#TESTA QUANTIDADE INVÁLIDA NO ITEM.
@pytest.mark.parametrize("qtd", [0, -1])
def test_item_quantidade_invalida(qtd):
    with pytest.raises(ValueError):
        ItemPedido("Pizza", qtd, 30.0)

#TESTA O TOTAL DO PEDIDO.
def test_total_pedido(pedido):
    assert pedido.total() == 68.0

#TESTA ENTRADA INVÁLIDA AO ADICIONAR ITEM.
def test_adicionar_item_invalido(pedido):
    with pytest.raises(ValueError):
        pedido.adicionar_item("Pizza")

#TESTA A ALTERAÇÃO DE STATUS E ENTRADAS INVÁLIDAS.
def test_alterar_status(pedido):
    pedido.alterar_status(StatusPedido.EM_PREPARO)
    assert pedido.status == StatusPedido.EM_PREPARO
    with pytest.raises(ValueError):
        pedido.alterar_status("PRONTO")
    assert pedido.status == StatusPedido.EM_PREPARO

#TESTA O TOTAL DO DELIVERY COM A TAXA DE ENTREGA.
def test_total_delivery():
    p = PedidoDelivery(2, "Rua A, 10", 5.0)
    p.adicionar_item(ItemPedido("Pizza", 1, 30.0))
    assert p.total() == 35.0