from comanda_link.repositories.pedidoRepository import PedidoRepository
from comanda_link.domain.pedido.pedidoDelivery import PedidoDelivery

class PedidoDeliveryRepository:
    def __init__(self, caminho_db=None):
        if caminho_db is None:
            self.repo = PedidoRepository()
        else:
            self.repo = PedidoRepository(caminho_db)

    #SALVA UM PEDIDO DE DELIVERY.
    def salvar(self, pedido: PedidoDelivery):
        if not isinstance(pedido, PedidoDelivery):
            raise ValueError("Pedido de delivery não reconhecido!")
        self.repo.salvar(pedido)

    #BUSCA UM PEDIDO DE DELIVERY PELO ID. RETORNA None SE NÃO EXISTIR OU NÃO FOR DELIVERY.
    def buscar_por_id(self, id_pedido):
        pedido = self.repo.buscar_por_id(id_pedido)
        if isinstance(pedido, PedidoDelivery):
            return pedido
        return None

    #LISTA SÓ OS PEDIDOS DE DELIVERY.
    def listar(self):
        return [p for p in self.repo.listar() if isinstance(p, PedidoDelivery)]

    #REMOVE UM PEDIDO DE DELIVERY. RETORNA True SE REMOVEU.
    def remover(self, id_pedido):
        if self.buscar_por_id(id_pedido) is None:
            return False
        return self.repo.remover(id_pedido)