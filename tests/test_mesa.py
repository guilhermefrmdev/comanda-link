import pytest
from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.mesa.statusMesaEnum import StatusMesa

#CRIA UMA MESA FICTÍCIA COM O NÚMERO 15 E COM O STATUS "DISPONÍVEL".
@pytest.fixture
def mesa():
    return Mesa(15, StatusMesa.DISPONIVEL)

#TESTA O MÉTODO PARA ALTERAR O STATUS DA MESA.
def test_alterar_status_mesa_enum(mesa):
    assert mesa.status == StatusMesa.DISPONIVEL

    mesa.alterar_status(StatusMesa.EM_USO)

    assert mesa.status == StatusMesa.EM_USO

#TESTA ENTRADAS INVÁLIDAS COM TIPOS DIFERENTES.
@pytest.mark.parametrize("status_invalido", ["EM_USO", "DISPONIVEL", None, 1])
def test_alterar_status_invalido_levanta_erro(mesa, status_invalido):
    with pytest.raises(ValueError):
        mesa.alterar_status(status_invalido)

#TESTA SE, DEPOIS DA TENTATIVA INVÁLIDA, O STATUS CONTINUA COMO ESTAVA ANTERIORMENTE.
def test_alterar_status_invalido_nao_muda_o_status(mesa):
    with pytest.raises(ValueError):
        mesa.alterar_status("EM_USO")

    assert mesa.status == StatusMesa.DISPONIVEL