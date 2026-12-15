from enum import Enum

#ENUMERA OS STATUS QUE O PEDIDO PODE TER.
class StatusPedido(Enum):
    ABERTO = 1
    EM_PREPARO = 2
    PRONTO = 3
    ENTREGUE = 4