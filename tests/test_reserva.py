from datetime import time
from unittest.mock import Mock

import pytest

from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.mesa.statusMesaEnum import StatusMesa
from comanda_link.domain.reserva.reserva import Reserva, ReservaInvalidaError
from comanda_link.domain.reserva.statusReservaEnum import StatusReserva

#É CRIADA UMA MESA PARA CADA TESTE.
@pytest.fixture
def mesa():
    return Mesa(1, StatusMesa.DISPONIVEL)

#É CRIADO UM CLIENTE PARA CADA TESTE.
@pytest.fixture
def cliente():
    return Mock()

#É CRIADA UMA RESERVA PARA CADA TESTE.
@pytest.fixture
def reserva(mesa, cliente):
    return Reserva(mesa, cliente, "19:30")



#VERIFICA SE O SISTEMA GUARDA OS DADOS REGISTRADOS QUANDO UMA RESERVA É FEITA.
def test_criar_reserva_guarda_os_dados(mesa, cliente):
    reserva = Reserva(mesa, cliente, "19:30")

    assert reserva.mesa is mesa
    assert reserva.cliente is cliente
    assert reserva.horario == time(19, 30)
    assert reserva.status == StatusReserva.ATIVA

#VERIFICA SE O SISTEMA MARCA A MESA COMO RESERVADA APÓS UMA RESERVA.
def test_criar_reserva_marca_mesa_como_reservada(mesa, cliente):
    Reserva(mesa, cliente, "19:30")

    assert mesa.status == StatusMesa.RESERVADA

#RODA O MESMO TESTE COM DIFERENTES VALORES PARA A CONVERSÃO DO HORÁRIO INFORMADO.
@pytest.mark.parametrize("texto, esperado", [
    ("00:00", time(0, 0)),
    ("19:30", time(19, 30)),
    ("23:59", time(23, 59)),
])
def test_horario_valido_e_convertido_para_time(mesa, cliente, texto, esperado):
    reserva = Reserva(mesa, cliente, texto)

    assert reserva.horario == esperado

#RODA O MESMO TESTE COM DIFERENTES VALORES PARA A TENTATIVA DE RESERVAR UMA MESA INDISPONÍVEL.
@pytest.mark.parametrize("status", [StatusMesa.RESERVADA, StatusMesa.EM_USO])
def test_nao_reserva_mesa_indisponivel(cliente, status):
    mesa = Mesa(1, status)

    with pytest.raises(ReservaInvalidaError, match="indisponível"):
        Reserva(mesa, cliente, "19:30")

    assert mesa.status == status  # a mesa não foi alterada

#RODA O MESMO TESTE COM DIFERENTES VALORES PARA TENTATIVA DE RESERVAR UMA MESA INFORMANDO UM HORÁRIO INVÁLIDO.
@pytest.mark.parametrize("horario_invalido", [
    "abc", "", "25:00", "19:60", "19-30", "1930", None, 1930,
])
def test_horario_invalido_nao_cria_reserva(mesa, cliente, horario_invalido):
    with pytest.raises(ValueError, match="HH:MM"):
        Reserva(mesa, cliente, horario_invalido)

    assert mesa.status == StatusMesa.DISPONIVEL  # a mesa não ficou reservada


#VERIFICA SE O SISTEMA MUDA O STATUS DA MESA PARA "EM USO" E O DA RESERVA PARA "CONCLUÍDA" QUANDO É FEITO O CHECK-IN.
def test_check_in_coloca_mesa_em_uso_e_conclui_reserva(reserva, mesa):
    reserva.check_in()

    assert mesa.status == StatusMesa.EM_USO
    assert reserva.status == StatusReserva.CONCLUIDA

#VERIFICA SE O SISTEMA GERA ERRO AO TENTAR FAZER CHECK-IN DUAS VEZES EM UMA MESA.
def test_check_in_duas_vezes_gera_erro(reserva):
    reserva.check_in()

    with pytest.raises(ReservaInvalidaError, match="não está ativa"):
        reserva.check_in()

#VERIFICA SE O SISTEMA GERA ERRO AO TENTAR FAZER CHECK-IN EM UMA MESA QUE A RESERVA FOI CANCELADA.
def test_check_in_em_reserva_cancelada_gera_erro(reserva, mesa):
    reserva.cancelar_reserva()

    with pytest.raises(ReservaInvalidaError):
        reserva.check_in()

    assert mesa.status == StatusMesa.DISPONIVEL


#VERIFICA SE O SISTEMA MUDA O STATUS DA MESA PARA "DISPONÍVEL" E O DA RESERVA PARA "CANCELADA" QUANDO A RESERVA É CANCELADA.
def test_cancelar_libera_a_mesa_e_cancela_a_reserva(reserva, mesa):
    reserva.cancelar_reserva()

    assert mesa.status == StatusMesa.DISPONIVEL
    assert reserva.status == StatusReserva.CANCELADA

#VERIFICA SE O SISTEMA GERA ERRO AO TENTAR FAZER DOIS CANCELAMENTOS DE RESERVA DE UMA MESA.
def test_cancelar_duas_vezes_gera_erro(reserva):
    reserva.cancelar_reserva()

    with pytest.raises(ReservaInvalidaError, match="não está ativa"):
        reserva.cancelar_reserva()

#VERIFICA SE O SISTEMA GERA ERRO AO TENTAR FAZER O CANCELAMENTO APÓS O CHECK-IN E DEIXA O STATUS DA MESA EM "EM USO". 
def test_cancelar_depois_do_check_in_gera_erro_e_mantem_mesa_em_uso(reserva, mesa):
    reserva.check_in()

    with pytest.raises(ReservaInvalidaError):
        reserva.cancelar_reserva()

    assert mesa.status == StatusMesa.EM_USO

#VERIFICA SE O SISTEMA PERMITE QUE UMA MESA PODE SER RESERVADA NOVAMENTE.
def test_mesa_cancelada_pode_ser_reservada_novamente(reserva, mesa, cliente):
    reserva.cancelar_reserva()

    nova = Reserva(mesa, cliente, "20:00")

    assert nova.status == StatusReserva.ATIVA
    assert mesa.status == StatusMesa.RESERVADA


#VERIFICA SE O SISTEMA PERMITE ALTERAR O HORÁRIO DE UMA RESERVA.
def test_alterar_horario(reserva):
    reserva.alterar_horario("21:15")

    assert reserva.horario == time(21, 15)

#VERIFICA SE O SISTEMA MANTEM O HORÁRIO ANTERIOR AO TENTAR ALTERAR O HORÁRIO PARA UM HORÁRIO INVÁLIDO.
def test_alterar_para_horario_invalido_mantem_o_anterior(reserva):
    with pytest.raises(ValueError, match="HH:MM"):
        reserva.alterar_horario("25:99")

    assert reserva.horario == time(19, 30)

#VERIFICA SE O SISTEMA NÃO PERMITE ALTERAR HORÁRIO DE UMA RESERVA CANCELADA.
def test_nao_altera_horario_de_reserva_cancelada(reserva):
    reserva.cancelar_reserva()

    with pytest.raises(ReservaInvalidaError):
        reserva.alterar_horario("21:00")

    assert reserva.horario == time(19, 30)

#VERIFICA SE O SISTEMA NÃO PERMITE ALTERAR HORÁRIO DE UMA RESERVA JÁ CONCLUÍDA.
def test_nao_altera_horario_de_reserva_concluida(reserva):
    reserva.check_in()

    with pytest.raises(ReservaInvalidaError):
        reserva.alterar_horario("21:00")

    assert reserva.horario == time(19, 30)