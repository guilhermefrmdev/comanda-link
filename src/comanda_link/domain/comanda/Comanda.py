from comanda_link.domain.comanda.StatusComandaEnum import StatusComanda
from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.funcionario.garcom import Garcom
from comanda_link.domain.pedido.pedido import Pedido
from comanda_link.domain.observer.observador import Observador           
from comanda_link.enums.TipoEventoEnum import TipoEvento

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
                observadores: list[Observador]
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
        if not isinstance(novo_observador, Observador):
            raise TypeError("Tipo de observador inválido")
    
        self.observadores.append(novo_observador)

    def remover_observador(self, observador):
        if not isinstance(observador, Observador):
           raise TypeError("Tipo de observador inválido")

        if not observador in self.observadores:
            raise Exception("Observador não encontrado")

        self.observadores.remove(observador)

    def notificar(self, evento: TipoEvento, dados: dict):
        if not isinstance(evento, TipoEvento):
            raise TypeError("Tipo de evento inválido")

        pedido = dados.get("pedido")
        if not isinstance(pedido,Pedido):
            raise TypeError("Tipo de pedido inválido")

        if not self.observadores:
            raise Exception("Nenhum observador registrado")
        
        for observador in self.observadores:
            observador.atualizar(evento, dados)