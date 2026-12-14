import json
import sqlite3
from pathlib import Path
from comanda_link.domain.pedido.pedido import Pedido
from comanda_link.domain.pedido.pedidoDelivery import PedidoDelivery
from comanda_link.domain.pedido.itemPedido import ItemPedido
from comanda_link.domain.pedido.statusPedidoEnum import StatusPedido

CAMINHO_PADRAO = Path(__file__).resolve().parent.parent / "database" / "database.db"

class PedidoRepository:
    def __init__(self, caminho_db=CAMINHO_PADRAO):
        self.conexao = sqlite3.connect(caminho_db)
        self.conexao.execute(
            "CREATE TABLE IF NOT EXISTS pedidos ("
            "id_pedido INTEGER PRIMARY KEY, status INTEGER, "
            "endereco TEXT, taxa_entrega REAL, itens TEXT)")
        self.conexao.commit()

    #SALVA UM PEDIDO. SE O ID JÁ EXISTIR, SUBSTITUI.
    def salvar(self, pedido):
        endereco = None
        taxa = None
        if isinstance(pedido, PedidoDelivery):
            endereco = pedido.endereco
            taxa = pedido.taxa_entrega
        itens = json.dumps(
            [[i.produto, i.quantidade, i.preco_unitario] for i in pedido.itens])
        self.conexao.execute(
            "INSERT OR REPLACE INTO pedidos VALUES (?, ?, ?, ?, ?)",
            (pedido.id_pedido, pedido.status.value, endereco, taxa, itens))
        self.conexao.commit()

    #TRANSFORMA UMA LINHA DO BANCO EM UM OBJETO PEDIDO.
    def _montar(self, linha):
        id_pedido, status, endereco, taxa, itens = linha
        status = StatusPedido(status)
        if endereco is not None:
            pedido = PedidoDelivery(id_pedido, endereco, taxa, status)
        else:
            pedido = Pedido(id_pedido, status)
        for produto, quantidade, preco in json.loads(itens):
            pedido.adicionar_item(ItemPedido(produto, quantidade, preco))
        return pedido

    #BUSCA UM PEDIDO PELO ID. RETORNA None SE NÃO EXISTIR.
    def buscar_por_id(self, id_pedido):
        linha = self.conexao.execute(
            "SELECT id_pedido, status, endereco, taxa_entrega, itens "
            "FROM pedidos WHERE id_pedido = ?", (id_pedido,)).fetchone()
        if linha is None:
            return None
        return self._montar(linha)

    #LISTA TODOS OS PEDIDOS SALVOS.
    def listar(self):
        linhas = self.conexao.execute(
            "SELECT id_pedido, status, endereco, taxa_entrega, itens "
            "FROM pedidos ORDER BY id_pedido").fetchall()
        return [self._montar(linha) for linha in linhas]

    #REMOVE UM PEDIDO. RETORNA True SE REMOVEU.
    def remover(self, id_pedido):
        cursor = self.conexao.execute(
            "DELETE FROM pedidos WHERE id_pedido = ?", (id_pedido,))
        self.conexao.commit()
        return cursor.rowcount > 0