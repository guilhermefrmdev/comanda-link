from .statusMesaEnum import StatusMesa

class Mesa:
    def __init__(self, numero, status: StatusMesa):
        self.numero = numero
        self.status = status

    #ALTERA O STATUS DA MESA, USANDO A CLASSE <<ENUM>> "STATUSMESA" COMO BASE.
    def alterar_status(self, status: StatusMesa):
        if not isinstance(status, StatusMesa):
            raise ValueError("Status não reconhecido!")
        self.status = status