from .pedido import Pedido
from ...enums.statusPedidoEnum import StatusPedido

class PedidoDelivery(Pedido):
    def __init__(self, id_pedido, endereco: str, taxa_entrega: float,
                 status: StatusPedido = StatusPedido.ABERTO):
        super().__init__(id_pedido, status)
        if taxa_entrega < 0:
            raise ValueError("Taxa de entrega não pode ser negativa!")
        self.endereco = endereco
        self.taxa_entrega = taxa_entrega

    #CALCULA O TOTAL DO PEDIDO MAIS A TAXA DE ENTREGA.
    def total(self):
        return super().total() + self.taxa_entrega