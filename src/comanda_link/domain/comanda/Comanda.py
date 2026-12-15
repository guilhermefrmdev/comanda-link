from comanda_link.domain.comanda.StatusComandaEnum import StatusComanda
from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.funcionario.garcom import Garcom
from comanda_link.domain.pedido.pedido import Pedido
# from comanda_link.domain.observer                     # importar classe após implementação

class Comanda:
    """
    Classe que agrupa pedidos diversos para prestar contas e observar pendências. 
    
    Cada comanda deve ser gerada por um garçom e conter observadores.

    Attributes:

        mesa: Mesa
        garcom: Garcom
        status: StatusComanda
        lista_de_pedidos: list[Pedido]
        observadores: observer
    """
    def __init__(self, 
                mesa: Mesa, 
                garcom: Garcom, 
                status: StatusComanda, 
                lista_de_pedidos: list[Pedido], 
                observadores = []
            ):
        self.mesa = mesa
        self.garcom = garcom
        self.status = status
        self.lista_de_pedidos = lista_de_pedidos
        self.observadores = observadores

    def alterar_status(self, novo_status):
        if not isinstance(novo_status, StatusComanda):
            raise TypeError("Tipo de status inválido")

        self.status = novo_status

    def adicionar_observador(self, novo_observador):
        #if not isinstance(novo_observador, observer):
        #    raise TypeError("Tipo de observador inválido")
        # adicionar após a implementação dos observadores

        if novo_observador in self.observadores:
            raise Exception("Observador já adicionado")
        
        self.observadores.append(novo_observador)

    def remover_observador(self, observador):
        #if not isinstance(observador, observer):
        #    raise TypeError("Tipo de observador inválido")
        # adicionar após a implementação dos observadores

        if not observador in self.observadores:
            raise Exception("Observador não encontrado")

        self.observadores.remove(observador)