from .pedido import Pedido
from ...enums.statusPedidoEnum import StatusPedido

#PEDIDO FEITO PARA ENTREGA: É UM PEDIDO COMUM COM ENDEREÇO E TAXA DE ENTREGA.
class PedidoDelivery(Pedido):
    #CRIA O PEDIDO DE DELIVERY, VALIDANDO A TAXA DE ENTREGA.
    def __init__(self, id_pedido: int, endereco: str, taxa_entrega: float,
                 status: StatusPedido = StatusPedido.ABERTO) -> None:
        super().__init__(id_pedido, status)
        if taxa_entrega < 0:
            raise ValueError("Taxa de entrega não pode ser negativa!")
        self.endereco = endereco            #ENDEREÇO DE ENTREGA.
        self.taxa_entrega = taxa_entrega    #VALOR DA TAXA DE ENTREGA.

    #CALCULA O TOTAL DO PEDIDO MAIS A TAXA DE ENTREGA.
    def total(self) -> float:
        return super().total() + self.taxa_entrega