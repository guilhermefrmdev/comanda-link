from ...enums.statusPedidoEnum import StatusPedido
from .itemPedido import ItemPedido

class Pedido:
    def __init__(self, id_pedido, status: StatusPedido = StatusPedido.ABERTO):
        self.id_pedido = id_pedido
        self.status = status
        self.itens = []

    #ADICIONA UM ITEM AO PEDIDO.
    def adicionar_item(self, item: ItemPedido):
        if not isinstance(item, ItemPedido):
            raise ValueError("Item não reconhecido!")
        self.itens.append(item)

    #ALTERA O STATUS DO PEDIDO, USANDO A CLASSE <<ENUM>> "STATUSPEDIDO" COMO BASE.
    def alterar_status(self, status: StatusPedido):
        if not isinstance(status, StatusPedido):
            raise ValueError("Status não reconhecido!")
        self.status = status

    #CALCULA O TOTAL DO PEDIDO SOMANDO OS SUBTOTAIS DOS ITENS.
    def total(self):
        return sum(item.subtotal() for item in self.itens)