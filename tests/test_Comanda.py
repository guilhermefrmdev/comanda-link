import pytest
from comanda_link.domain.comanda.comanda import Comanda
from comanda_link.domain.comanda.status_comanda_enum import StatusComanda
from comanda_link.domain.funcionario.garcom import Garcom
from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.mesa.statusMesaEnum import StatusMesa

# criação de objeto para utilizar nos testes
@pytest.fixture
def comanda() -> Comanda:
    """Cria uma comanda válida e isolada para cada teste.

    Returns:
        Comanda aberta com mesa, garçom e listas próprias.
    """
    return Comanda(
        mesa=Mesa(1, StatusMesa.EM_USO),
        garcom=Garcom(1, "João"),
        status=StatusComanda.ABERTA,
        lista_de_pedidos=[],
        observadores=[],
    )

# teste para alterar status
def test_alterar_status_comanda(comanda: Comanda) -> None:
    """Verifica a alteração de um estado válido."""
    assert comanda.status == StatusComanda.ABERTA

    comanda.alterar_status(StatusComanda.PAGA)

    assert comanda.status == StatusComanda.PAGA

# testa entradas inválidas
@pytest.mark.parametrize("status_invalido", ["FECHADA", "CANCELADA", None, 1])
def test_alterar_status_invalido(comanda: Comanda, status_invalido: object) -> None:
    """Verifica a rejeição de estados com tipo inválido."""
    with pytest.raises(TypeError, match="Tipo de status inválido"):
        comanda.alterar_status(status_invalido) #type: ignore

# testa se o erro foi achado e o status não foi alterado
def test_alterar_status_invalido_nao_muda_o_status(comanda: Comanda) -> None:
    """Verifica a preservação do estado após rejeitar uma entrada inválida."""
    with pytest.raises(TypeError, match="Tipo de status inválido"):
        comanda.alterar_status("EM_USO") #type: ignore

    assert comanda.status == StatusComanda.ABERTA

# testar pedidos adicionados e retirados

# testar observadores adicionados e retirados
