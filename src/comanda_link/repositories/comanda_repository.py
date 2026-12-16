"""Persistência de comandas e cópias de suas associações no SQLite."""

import json
from pathlib import Path
import sqlite3

from comanda_link.domain.comanda.comanda import Comanda
from comanda_link.domain.comanda.status_comanda_enum import StatusComanda
from comanda_link.domain.funcionario.garcom import Garcom
from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.mesa.statusMesaEnum import StatusMesa
from comanda_link.domain.pedido.itemPedido import ItemPedido
from comanda_link.domain.pedido.pedido import Pedido
from comanda_link.domain.pedido.pedidoDelivery import PedidoDelivery
from comanda_link.domain.pedido.statusPedidoEnum import StatusPedido

CAMINHO_PADRAO = Path(__file__).resolve().parent.parent / "database" / "database.db"


class ComandaRepository:
    """Armazena comandas sem persistir observadores ou emitir eventos.

    Mesa, garçom e pedidos são cópias do estado salvo na comanda. Alterações
    nos respectivos repositórios não modificam automaticamente essas cópias.
    O identificador é fornecido pelo chamador, pois não faz parte de Comanda.
    """

    def __init__(self, caminho_db: Path | str = CAMINHO_PADRAO) -> None:
        """Abre a conexão e cria a tabela, caso necessário.

        Args:
            caminho_db: Caminho do arquivo SQLite ou ``":memory:"``.
        """
        if str(caminho_db) != ":memory:":
            Path(caminho_db).parent.mkdir(parents=True, exist_ok=True)
        self.conexao = sqlite3.connect(caminho_db)
        self.conexao.row_factory = sqlite3.Row
        with self.conexao:
            self.conexao.execute(
                "CREATE TABLE IF NOT EXISTS comandas ("
                "id_comanda INTEGER PRIMARY KEY, "
                "status INTEGER NOT NULL, mesa_numero INTEGER NOT NULL, "
                "mesa_status INTEGER NOT NULL, garcom_id INTEGER NOT NULL, "
                "garcom_nome TEXT NOT NULL, pedidos TEXT NOT NULL)"
            )

    def salvar(self, comanda: Comanda, id_comanda: int) -> None:
        """Insere ou atualiza a comanda em uma única transação.

        Args:
            comanda: Comanda a salvar, sem modificar seus atributos.
            id_comanda: Identificador inteiro positivo controlado pelo chamador.
                Reutilizar um identificador atualiza o registro correspondente.

        Raises:
            TypeError: Se o objeto não for uma Comanda.
            ValueError: Se o identificador informado não for inteiro positivo.
        """
        if not isinstance(comanda, Comanda):
            raise TypeError("Tipo de comanda inválido")
        if type(id_comanda) is not int or id_comanda <= 0:
            raise ValueError("O identificador da comanda deve ser inteiro positivo")

        pedidos = json.dumps(
            [self._serializar_pedido(pedido) for pedido in comanda.lista_de_pedidos],
            ensure_ascii=False,
        )
        with self.conexao:
            self.conexao.execute(
                "INSERT INTO comandas (id_comanda, status, mesa_numero, "
                "mesa_status, garcom_id, garcom_nome, pedidos) "
                "VALUES (?, ?, ?, ?, ?, ?, ?) "
                "ON CONFLICT(id_comanda) DO UPDATE SET "
                "status = excluded.status, mesa_numero = excluded.mesa_numero, "
                "mesa_status = excluded.mesa_status, garcom_id = excluded.garcom_id, "
                "garcom_nome = excluded.garcom_nome, pedidos = excluded.pedidos",
                (
                    id_comanda, comanda.status.value, comanda.mesa.numero,
                    comanda.mesa.status.value, comanda.garcom.id,
                    comanda.garcom.nome, pedidos,
                ),
            )

    def buscar_por_id(self, id_comanda: int) -> Comanda | None:
        """Busca uma comanda pelo identificador.

        Args:
            id_comanda: Identificador da comanda.

        Returns:
            Comanda sem observadores, ou None se não encontrada.
        """
        linha = self.conexao.execute(
            "SELECT * FROM comandas WHERE id_comanda = ?", (id_comanda,)
        ).fetchone()
        return None if linha is None else self._montar(linha)

    def listar(self) -> list[Comanda]:
        """Recupera as comandas armazenadas.

        Returns:
            Comandas sem observadores, ordenadas pelo identificador. Os IDs
            não são adicionados aos objetos e devem ser mantidos pelo chamador.
        """
        linhas = self.conexao.execute(
            "SELECT * FROM comandas ORDER BY id_comanda"
        ).fetchall()
        return [self._montar(linha) for linha in linhas]

    def remover(self, id_comanda: int) -> bool:
        """Remove uma comanda e suas cópias de dados associados.

        Args:
            id_comanda: Identificador da comanda a remover.

        Returns:
            True se houve remoção; False se a comanda não existe.
        """
        with self.conexao:
            cursor = self.conexao.execute(
                "DELETE FROM comandas WHERE id_comanda = ?", (id_comanda,)
            )
        return cursor.rowcount > 0

    @staticmethod
    def _serializar_pedido(pedido: Pedido) -> dict[str, object]:
        """Converte um pedido em dados compatíveis com JSON.

        Args:
            pedido: Pedido comum ou de delivery.

        Returns:
            Dados do pedido, incluindo itens e informações de entrega.

        Raises:
            TypeError: Se o objeto não for um Pedido.
        """
        if not isinstance(pedido, Pedido):
            raise TypeError("Tipo de pedido inválido")
        dados: dict[str, object] = {
            "id_pedido": pedido.id_pedido,
            "status": pedido.status.value,
            "delivery": isinstance(pedido, PedidoDelivery),
            "itens": [
                [item.produto, item.quantidade, item.preco_unitario]
                for item in pedido.itens
            ],
        }
        if isinstance(pedido, PedidoDelivery):
            dados.update(endereco=pedido.endereco, taxa_entrega=pedido.taxa_entrega)
        return dados

    @staticmethod
    def _montar(linha: sqlite3.Row) -> Comanda:
        """Reconstrói uma comanda sem executar notificações.

        Args:
            linha: Registro retornado pela consulta SQLite.

        Returns:
            Comanda com suas associações reconstruídas e observadores vazios.
        """
        pedidos: list[Pedido] = []
        for dados in json.loads(linha["pedidos"]):
            status = StatusPedido(dados["status"])
            if dados["delivery"]:
                pedido = PedidoDelivery(
                    dados["id_pedido"], dados["endereco"], dados["taxa_entrega"], status
                )
            else:
                pedido = Pedido(dados["id_pedido"], status)
            for produto, quantidade, preco in dados["itens"]:
                pedido.adicionar_item(ItemPedido(produto, quantidade, preco))
            pedidos.append(pedido)
        return Comanda(
            mesa=Mesa(linha["mesa_numero"], StatusMesa(linha["mesa_status"])),
            garcom=Garcom(linha["garcom_id"], linha["garcom_nome"]),
            status=StatusComanda(linha["status"]),
            lista_de_pedidos=pedidos,
            observadores=[],
        )
