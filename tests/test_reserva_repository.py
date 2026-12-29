from datetime import time
import pytest

from comanda_link.domain.cliente.cliente import Cliente
from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.reserva.reserva import Reserva
from comanda_link.enums.statusMesaEnum import StatusMesa
from comanda_link.enums.statusReservaEnum import StatusReserva
from comanda_link.repositories.reserva_repository import ReservaRepository


@pytest.fixture
def repo():
    return ReservaRepository(":memory:")


@pytest.fixture
def cliente():
    return Cliente(1, "Carlos", "Rua A", "88999990000")


def test_salvar_e_buscar_por_mesa(repo, cliente):
    mesa = Mesa(1, StatusMesa.DISPONIVEL)
    reserva = Reserva(mesa, cliente, "19:30")

    repo.salvar(reserva)
    achada = repo.buscar_por_mesa(1)

    assert achada is not None
    assert achada.mesa.numero == 1
    assert achada.mesa.status == StatusMesa.RESERVADA
    assert achada.cliente.id == 1
    assert achada.cliente.nome == "Carlos"
    assert achada.cliente.endereco == "Rua A"
    assert achada.cliente.telefone == "88999990000"
    assert achada.horario == time(19, 30)
    assert achada.status == StatusReserva.ATIVA


@pytest.mark.parametrize(
    "acao, status_reserva_esperado, status_mesa_esperado",
    [
        ("check_in", StatusReserva.CONCLUIDA, StatusMesa.EM_USO),
        ("cancelar", StatusReserva.CANCELADA, StatusMesa.DISPONIVEL),
    ],
)
def test_salvar_atualiza_reserva_existente(
    repo, cliente, acao, status_reserva_esperado, status_mesa_esperado
):
    mesa = Mesa(5, StatusMesa.DISPONIVEL)
    reserva = Reserva(mesa, cliente, "19:30")
    repo.salvar(reserva)

    reserva.alterar_horario("20:45")
    if acao == "check_in":
        reserva.check_in()
    else:
        reserva.cancelar_reserva()
    repo.salvar(reserva)

    achada = repo.buscar_por_mesa(5)
    assert achada is not None
    assert achada.horario == time(20, 45)
    assert achada.status == status_reserva_esperado
    assert achada.mesa.status == status_mesa_esperado
    assert len(repo.listar()) == 1


def test_salvar_objeto_invalido_levanta_erro(repo):
    with pytest.raises(ValueError):
        repo.salvar("reserva_invalida")


def test_buscar_por_mesa_inexistente(repo):
    assert repo.buscar_por_mesa(99) is None


def test_buscar_por_cliente(repo, cliente):
    outro_cliente = Cliente(2, "Maria", "Rua B", "88988880000")

    repo.salvar(Reserva(Mesa(4, StatusMesa.DISPONIVEL), cliente, "19:00"))
    repo.salvar(Reserva(Mesa(2, StatusMesa.DISPONIVEL), outro_cliente, "20:00"))
    repo.salvar(Reserva(Mesa(1, StatusMesa.DISPONIVEL), cliente, "21:00"))

    reservas_cliente = repo.buscar_por_cliente(1)
    assert [r.mesa.numero for r in reservas_cliente] == [1, 4]
    assert repo.buscar_por_cliente(99) == []


def test_listar_e_remover(repo, cliente):
    repo.salvar(Reserva(Mesa(3, StatusMesa.DISPONIVEL), cliente, "19:00"))
    repo.salvar(Reserva(Mesa(1, StatusMesa.DISPONIVEL), cliente, "20:00"))

    reservas = repo.listar()
    assert [r.mesa.numero for r in reservas] == [1, 3]
    assert repo.remover(1) is True
    assert repo.remover(1) is False
    assert [r.mesa.numero for r in repo.listar()] == [3]
