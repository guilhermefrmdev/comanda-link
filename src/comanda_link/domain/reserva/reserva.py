from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.enums.statusMesaEnum import StatusMesa
from ...enums.statusReservaEnum import StatusReserva
from comanda_link.domain.cliente.cliente import Cliente

from datetime import datetime, time

class ReservaInvalidaError(Exception):
    """Exceção para quando a operação não for permitida no estado atual da reserva ou da mesa."""

class Reserva:
    """Responsável por iniciar, alterar o horário, fazer check-in ou cancelar uma reserva."""

    def __init__(self, mesa: Mesa, cliente: Cliente, horario: str):
        #VERIFICA SE A MESA ESTÁ DISPONÍVEL ANTES DE CRIAR UMA RESERVA.
        if mesa.status != StatusMesa.DISPONIVEL:
            raise ReservaInvalidaError("A mesa está indisponível!")

        self.mesa = mesa
        self.cliente = cliente
        self.horario = self._converter_horario(horario)
        self.status = StatusReserva.ATIVA
        self.mesa.alterar_status(StatusMesa.RESERVADA)

    #CONVERTE O FORMATO DO HORÁRIO DE STRING PARA TIME E VALIDA SE FOI USADO O FORMATO CERTO (HH:MM).
    @staticmethod
    def _converter_horario(horario:str) -> time:
        try:
            return datetime.strptime(horario, "%H:%M").time()
        except (ValueError, TypeError):
            raise ValueError("Horário inválido! Use o formato HH:MM") from None

    #EXIGE QUE A RESERVA ESTEJA ATIVA
    def _exigir_ativa(self):
        if self.status != StatusReserva.ATIVA:
            raise ReservaInvalidaError("A reserva não está ativa!")

    #CONCLUI A RESERVA E MUDA O STATUS DA MESA PARA "EM USO".
    def check_in(self):
        self._exigir_ativa()
        self.mesa.alterar_status(StatusMesa.EM_USO)
        self.status = StatusReserva.CONCLUIDA

    #CANCELA A RESERVA E VOLTA O STATUS DA MESA PARA "DISPONÍVEL".
    def cancelar_reserva(self):
        self._exigir_ativa()
        self.mesa.alterar_status(StatusMesa.DISPONIVEL)
        self.status = StatusReserva.CANCELADA

    #ALTERA O HORÁRIO DA RESERVA EM RELAÇÃO COM O HORÁRIO INFORMADO ANTERIORMENTE.
    def alterar_horario(self, novo_horario):
        self._exigir_ativa()
        self.horario = self._converter_horario(novo_horario)