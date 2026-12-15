from comanda_link.domain.pedido.pedido import Pedido
from comanda_link.domain.observer.observador import Observador
from comanda_link.domain.cozinha.TipoEventoEnum import TipoEvento

# biblioteca para usar no lugar das listas
from collections import deque


class Cozinha(Observador):
    def __init__(self):
        self.fila_pedidos = deque()

    def atualizar(self, evento: TipoEvento,  dados: dict) -> None:
        if not isinstance(evento, TipoEvento):
            raise TypeError("Tipo de evento inválido")
    
        pedido = dados.get("pedido")
        if not isinstance(pedido, Pedido):
            raise ValueError("O evento deve conter um Pedido na chave 'pedido'")

        if evento == TipoEvento.PEDIDO_CRIADO:
            self.novo_pedido(pedido)
        elif evento == TipoEvento.PEDIDO_CANCELADO:                                     
            self.remove_pedido(pedido)
        else:                             #caso o primeiro pedido da fila foi feito                                                           
            self.proximo_pedido()

    def proximo_pedido(self):             # remove o primeiro pedido da fila
        if not self.fila_pedidos:
            return None
        return self.fila_pedidos.popleft()

    def novo_pedido(self, pedido: Pedido):       # insere o pedido no final da fila
        if not isinstance(pedido, Pedido):
            raise TypeError("Tipo de pedido inválido")
        
        if not self.fila_pedidos:
            return None
        
        self.fila_pedidos.append(pedido)
        return True

    def remove_pedido(self, pedido: Pedido):
        if not isinstance(pedido, Pedido):
            raise TypeError("Tipo de pedido inválido")
        
        if not self.fila_pedidos:
            return None

        if pedido in self.fila_pedidos:
            self.fila_pedidos.remove(pedido)
            return True
        else:
            raise Exception("Pedido não encontrado")