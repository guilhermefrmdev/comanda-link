from ...enums.statusMesaEnum import StatusMesa

class Mesa:
    """Responsável por cadastrar uma mesa com seu respectivo número e status."""

    def __init__(self, numero: int, status: StatusMesa):
        self.numero = numero
        self.status = status

    #ALTERA O STATUS DA MESA, USANDO A CLASSE <<ENUM>> "STATUSMESA" COMO BASE.
    def alterar_status(self, status: StatusMesa):
        if not isinstance(status, StatusMesa):
            raise ValueError("Status não reconhecido!")
        self.status = status