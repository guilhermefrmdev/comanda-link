import pytest
from comanda_link.repositories.pedidoRepository import PedidoRepository
from comanda_link.domain.pedido.pedido import Pedido
from comanda_link.domain.pedido.pedidoDelivery import PedidoDelivery
from comanda_link.domain.pedido.itemPedido import ItemPedido

#CRIA UM REPOSITÓRIO TEMPORÁRIO, SÓ NA MEMÓRIA.
@pytest.fixture
def repo():
    return PedidoRepository(":memory:")

#TESTA SALVAR E BUSCAR UM PEDIDO.
def test_salvar_e_buscar(repo):
    p = Pedido(1)
    p.adicionar_item(ItemPedido("Pizza", 2, 30.0))
    repo.salvar(p)
    assert repo.buscar_por_id(1).total() == 60.0

#TESTA SALVAR E BUSCAR UM PEDIDO DE DELIVERY.
def test_salvar_delivery(repo):
    p = PedidoDelivery(2, "Rua A, 10", 5.0)
    p.adicionar_item(ItemPedido("Pizza", 1, 30.0))
    repo.salvar(p)
    achado = repo.buscar_por_id(2)
    assert isinstance(achado, PedidoDelivery)
    assert achado.total() == 35.0

#TESTA BUSCAR UM PEDIDO QUE NÃO EXISTE.
def test_buscar_inexistente(repo):
    assert repo.buscar_por_id(99) is None

#TESTA LISTAR E REMOVER.
def test_listar_e_remover(repo):
    repo.salvar(Pedido(1))
    repo.salvar(Pedido(2))
    assert len(repo.listar()) == 2
    assert repo.remover(1) is True
    assert len(repo.listar()) == 1