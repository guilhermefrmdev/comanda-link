from comanda_link.domain.comanda.status_comanda_enum import StatusComanda
from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.funcionario.garcom import Garcom
from comanda_link.domain.pedido.pedido import Pedido
from comanda_link.domain.pedido.statusPedidoEnum import StatusPedido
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
                status: StatusComanda = StatusComanda.ABERTA, 
                lista_de_pedidos: list[Pedido] = [], 
                observadores: list[Observador] = []
            ):

        """Args:
                mesa: Objeto da classe Mesa que contém a comanda.
                garcom: Objeto Garcom responsavel por registrar pedidos e alterar status da comanda.
                status: Estado atual da comanda.
                lista_de_pedidos: Lista com os pedidos da comanda, começa vazia
                observadores: Classes que observam os eventos que ocorrem com uma comanda(ex.: comanda paga) e notifica a classe que observa.
        
        Raises:
            TypeError: Caso os tipos dos atributos estejam errados.
        """

        if not isinstance(mesa, Mesa):
            raise TypeError("Tipo de objeto mesa inválido")

        if not isinstance(garcom, Garcom):
            raise TypeError("Tipo de objeto garçom inválido")

        if not isinstance(status, StatusComanda):
            raise TypeError("Tipo de status inválido")

        self.mesa = mesa
        self.garcom = garcom
        self.status = status
        self.lista_de_pedidos = lista_de_pedidos
        self.observadores = observadores

    def alterar_status(self, novo_status: StatusComanda):
        """Altera o status atual da comanda

        Args:
            novo_status: Novo estado da comanda a ser definido.
        """
        if not isinstance(novo_status, StatusComanda):
            raise TypeError("Tipo de status inválido")

        self.status = novo_status

    def adicionar_observador(self, novo_observador: Observador):
        """Adiciona um observador a comanda
        
        Args:
            novo_observador: Entidade que vai checar os eventos da comanda e tratá-los.
        """
        if not isinstance(novo_observador, Observador):
            raise TypeError("Tipo de observador inválido")
    
        self.observadores.append(novo_observador)

    def remover_observador(self, observador: Observador):
        """Remove um observador da comanda.
        
        Args:
            observador: Observador dentro da comanda que vai ser removido.
        """
        if not isinstance(observador, Observador):
            raise TypeError("Tipo de observador inválido")

        if not observador in self.observadores:
            raise Exception("Observador não encontrado")

        self.observadores.remove(observador)

    def notificar(self, evento: TipoEvento, dados: dict):
        """Método que registra um evento que ocorre envolvendo a comanda. Registra esse evento nos observadores e os trata.

        Args:
            evento: Tipo do evento que ocorre(ex.: pedido que foi criado)
            dados: pedido a ser relacionado ao evento
        """
        if not isinstance(evento, TipoEvento):
            raise TypeError("Tipo de evento inválido")

        pedido = dados.get("pedido")
        if not isinstance(pedido,Pedido):
            raise TypeError("Tipo de pedido inválido")

        if not self.observadores:
            raise Exception("Nenhum observador registrado")
        
        for observador in self.observadores:
            observador.atualizar(evento, dados)

    def adicionar_pedido(self, pedido: Pedido):
        """Adiciona um pedido a lista da comanda e notifica os observadores.
        
        Args:
            pedido: Pedido a ser adicionado
        """
        if not isinstance(pedido, Pedido):
            raise TypeError("Tipo do objeto pedido inválido")

        self.lista_de_pedidos.append(pedido)
        self.notificar(TipoEvento.PEDIDO_CRIADO, {"pedido": pedido})

    def cancelar_pedido(self, pedido: Pedido):
        """Cancela um pedido da comanda e remove dos pedidos registrados.

        Args:
            pedido: Pedido a ser retirado
        """
        if not isinstance(pedido, Pedido):
            raise TypeError("Tipo do objeto pedido inválido")

        if not pedido in self.lista_de_pedidos:
            raise Exception("Pedido não encontrado")

        try:
            self.lista_de_pedidos.remove(pedido)
            self.notificar(TipoEvento.PEDIDO_CANCELADO, {"pedido": pedido})
        except ValueError:
            raise Exception("Erro ao remover pedido")

    def concluir_pedido(self, pedido: Pedido):
        """Marca um pedido como 'PRONTO' na comanda e nos observadores.
        
        Args:
            pedido: Pedido a ser concluído.
        """
        if not isinstance(pedido, Pedido):
            raise TypeError("Tipo do objeto pedido inválido")
        
        if not pedido in self.lista_de_pedidos:
            raise Exception("Pedido não encontrado")

        for aux in self.lista_de_pedidos:
            if aux == pedido:
                aux.alterar_status(StatusPedido.PRONTO)
                self.notificar(TipoEvento.PEDIDO_PRONTO, {"pedido": pedido})
                return

    # def pedido_entregue()
    # implementar PEDIDO_ENTREGUE na classe cozinha e realziar a função