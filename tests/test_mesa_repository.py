import pytest
from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.mesa.statusMesaEnum import StatusMesa
from comanda_link.repositories.mesa_repository import MesaRepository


@pytest.fixture
def repo():
    return MesaRepository(":memory:")


def test_salvar_e_buscar(repo):
    mesa = Mesa(1, StatusMesa.DISPONIVEL)
    repo.salvar(mesa)
    achada = repo.buscar_por_numero(1)
    assert achada is not None
    assert achada.numero == 1
    assert achada.status == StatusMesa.DISPONIVEL


def test_salvar_atualiza_status_existente(repo):
    mesa = Mesa(5, StatusMesa.DISPONIVEL)
    repo.salvar(mesa)

    mesa.alterar_status(StatusMesa.EM_USO)
    repo.salvar(mesa)

    achada = repo.buscar_por_numero(5)
    assert achada.status == StatusMesa.EM_USO


def test_salvar_objeto_invalido_levanta_erro(repo):
    with pytest.raises(ValueError):
        repo.salvar("mesa_invalida")


def test_buscar_inexistente(repo):
    assert repo.buscar_por_numero(99) is None


def test_listar_e_remover(repo):
    repo.salvar(Mesa(2, StatusMesa.RESERVADA))
    repo.salvar(Mesa(1, StatusMesa.DISPONIVEL))

    mesas = repo.listar()
    assert [m.numero for m in mesas] == [1, 2]
    assert repo.remover(1) is True
    assert repo.remover(1) is False
    assert len(repo.listar()) == 1
