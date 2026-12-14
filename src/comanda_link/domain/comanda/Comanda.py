from .StatusComandaEnum import StatusComanda

class Comanda:
    """
    Classe que agrupa pedidos diversos para prestar contas e observar pendências. 
    
    Cada comanda deve ser gerada por um garçom e conter observadores.

    atributos:

    mesa: Mesa
    garcom: Garcom
    status: StatusComanda
    lista_de_pedidos: list[Pedido]
    observadores: observer
    """
    def __init__(self, mesa: Mesa, garcom: Garcom, status: StatusComanda, lista_de_pedidos = [], observadores = []):
        self.mesa = mesa
        self.garcom = garcom
        self.status = status
        self.lista_de_pedidos = lista_de_pedidos
        self.observadores = observadores

    def alterar_status(self, novo_status):
        if not isinstance(novo_status, StatusComanda):
            raise TypeError("Tipo de status inválido")

        self.status = novo_status

