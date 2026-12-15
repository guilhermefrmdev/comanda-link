import pytest
from comanda_link.repositories.pedidoDeliveryRepository import PedidoDeliveryRepository
from comanda_link.domain.pedido.pedido import Pedido
from comanda_link.domain.pedido.pedidoDelivery import PedidoDelivery
from comanda_link.domain.pedido.itemPedido import ItemPedido

#CRIA UM REPOSITÓRIO TEMPORÁRIO, SÓ NA MEMÓRIA.
@pytest.fixture
def repo():
    return PedidoDeliveryRepository(":memory:")

#TESTA SALVAR E BUSCAR UM PEDIDO DE DELIVERY.
def test_salvar_e_buscar(repo):
    p = PedidoDelivery(1, "Rua A, 10", 5.0)
    p.adicionar_item(ItemPedido("Pizza", 1, 30.0))
    repo.salvar(p)
    achado = repo.buscar_por_id(1)
    assert achado.endereco == "Rua A, 10"
    assert achado.total() == 35.0

#TESTA QUE UM PEDIDO COMUM NÃO PODE SER SALVO AQUI.
def test_salvar_pedido_comum_levanta_erro(repo):
    with pytest.raises(ValueError):
        repo.salvar(Pedido(2))

#TESTA BUSCAR UM PEDIDO QUE NÃO EXISTE.
def test_buscar_inexistente(repo):
    assert repo.buscar_por_id(99) is None

#TESTA LISTAR E REMOVER.
def test_listar_e_remover(repo):
    repo.salvar(PedidoDelivery(1, "Rua A, 10", 5.0))
    repo.salvar(PedidoDelivery(2, "Rua B, 20", 7.0))
    assert len(repo.listar()) == 2
    assert repo.remover(1) is True
    assert repo.remover(1) is False
    assert len(repo.listar()) == 1