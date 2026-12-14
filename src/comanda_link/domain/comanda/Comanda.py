from .StatusComandaEnum import StatusComanda

class Comanda:
    def __init__(self, mesa: Mesa, garcom: Garcom, status: StatusComanda, lista_de_pedidos = [], observadores = []):
        self.mesa = mesa
        self.garcom = garcom
        self.status = status
        self.lista_de_pedidos = lista_de_pedidos
        self.observadores = observadores

    