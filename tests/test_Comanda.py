import pytest
from comanda_link.domain.comanda.Comanda import Comanda
from comanda_link.domain.comanda.StatusComandaEnum import StatusComanda

# criação de objeto para utilizar nos testes
@pytest.fixture
def comanda():
    return Comanda("Mesa", "Garcom", StatusComanda.ABERTA)

# teste para alterar status
def test_alterar_status_comanda(comanda):
    assert comanda.status == StatusComanda.ABERTA

    comanda.alterar_status(StatusComanda.PAGA)

    assert comanda.status == StatusComanda.PAGA

# testa entradas inválidas
@pytest.mark.parametrize("status_invalido", ["FECHADA", "CANCELADA", None, 1])
def test_alterar_status_invalido(comanda, status_invalido):
    with pytest.raises(ValueError):
        comanda.alterar_status(status_invalido)

# testa se o erro foi achado e o status não foi alterado
def test_alterar_status_invalido_nao_muda_o_status(comanda):
    with pytest.raises(ValueError):
        comanda.alterar_status("EM_USO")

    assert comanda.status == StatusComanda.ABERTA

# testar pedidos adicionados e retirados

# testar observadores adicionados e retirados