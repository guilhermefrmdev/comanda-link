from enum import Enum

class TipoEvento(Enum):
    PEDIDO_CRIADO = 1
    PEDIDO_CANCELADO = 2
    PEDIDO_PRONTO = 3