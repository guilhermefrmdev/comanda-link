from ...enums.statusPedidoEnum import StatusPedido
from .itemPedido import ItemPedido

#REPRESENTA UM PEDIDO COM SEUS ITENS E SEU STATUS.
class Pedido:
    #CRIA O PEDIDO, POR PADRÃO COM STATUS "ABERTO" E SEM ITENS.
    def __init__(self, id_pedido: int, status: StatusPedido = StatusPedido.ABERTO) -> None:
        self.id_pedido = id_pedido    #IDENTIFICADOR ÚNICO DO PEDIDO.
        self.status = status          #STATUS ATUAL DO PEDIDO.
        self.itens: list[ItemPedido] = []   #LISTA DE ITENS DO PEDIDO.

    #ADICIONA UM ITEM AO PEDIDO.
    def adicionar_item(self, item: ItemPedido) -> None:
        if not isinstance(item, ItemPedido):
            raise ValueError("Item não reconhecido!")
        self.itens.append(item)

    #ALTERA O STATUS DO PEDIDO, USANDO A CLASSE <<ENUM>> "STATUSPEDIDO" COMO BASE.
    def alterar_status(self, status: StatusPedido) -> None:
        if not isinstance(status, StatusPedido):
            raise ValueError("Status não reconhecido!")
        self.status = status

    #CALCULA O TOTAL DO PEDIDO SOMANDO OS SUBTOTAIS DOS ITENS.
    def total(self) -> float:
        return sum(item.subtotal() for item in self.itens)