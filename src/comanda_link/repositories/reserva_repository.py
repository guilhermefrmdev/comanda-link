"""Repositório responsável pela persistência das reservas."""

from pathlib import Path
import sqlite3

from comanda_link.domain.cliente.cliente import Cliente
from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.reserva.reserva import Reserva
from comanda_link.enums.statusMesaEnum import StatusMesa
from comanda_link.enums.statusReservaEnum import StatusReserva

CAMINHO_PADRAO = Path(__file__).resolve().parent.parent / "database" / "database.db"


class ReservaRepository:
    """Gerencia o armazenamento e a recuperação das reservas no SQLite."""

    def __init__(self, caminho_db: Path | str = CAMINHO_PADRAO) -> None:
        """Inicializa a conexão com o banco e garante a existência da tabela.

        Args:
            caminho_db: Caminho para o arquivo SQLite ou ``":memory:"``.
        """
        self.conexao = sqlite3.connect(caminho_db)
        self.conexao.execute(
            "CREATE TABLE IF NOT EXISTS reservas ("
            "mesa_numero INTEGER PRIMARY KEY, "
            "mesa_status INTEGER NOT NULL, "
            "cliente_id INTEGER NOT NULL, "
            "cliente_nome TEXT NOT NULL, "
            "cliente_endereco TEXT NOT NULL, "
            "cliente_telefone TEXT NOT NULL, "
            "horario TEXT NOT NULL, "
            "status INTEGER NOT NULL)"
        )
        self.conexao.commit()

    def _montar(
        self,
        linha: tuple[int, int, int, str, str, str, str, int],
    ) -> Reserva:
        """Reconstrói um objeto ``Reserva`` a partir de uma linha do banco."""
        (
            mesa_numero,
            mesa_status,
            cliente_id,
            cliente_nome,
            cliente_endereco,
            cliente_telefone,
            horario,
            status,
        ) = linha

        mesa = Mesa(mesa_numero, StatusMesa.DISPONIVEL)
        cliente = Cliente(
            id=cliente_id,
            nome=cliente_nome,
            endereco=cliente_endereco,
            telefone=cliente_telefone,
        )
        reserva = Reserva(mesa, cliente, horario)
        mesa.alterar_status(StatusMesa(mesa_status))
        reserva.status = StatusReserva(status)
        return reserva

    def salvar(self, reserva: Reserva) -> None:
        """Salva ou atualiza uma reserva no banco de dados."""
        if not isinstance(reserva, Reserva):
            raise ValueError("Reserva não reconhecida!")

        self.conexao.execute(
            "INSERT OR REPLACE INTO reservas VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                reserva.mesa.numero,
                reserva.mesa.status.value,
                reserva.cliente.id,
                reserva.cliente.nome,
                reserva.cliente.endereco,
                reserva.cliente.telefone,
                reserva.horario.strftime("%H:%M"),
                reserva.status.value,
            ),
        )
        self.conexao.commit()

    def buscar_por_mesa(self, numero_mesa: int) -> Reserva | None:
        """Busca uma reserva pelo número da mesa."""
        linha = self.conexao.execute(
            "SELECT mesa_numero, mesa_status, cliente_id, cliente_nome, "
            "cliente_endereco, cliente_telefone, horario, status "
            "FROM reservas WHERE mesa_numero = ?",
            (numero_mesa,),
        ).fetchone()
        if linha is None:
            return None

        return self._montar(linha)

    def buscar_por_cliente(self, cliente_id: int) -> list[Reserva]:
        """Lista as reservas associadas ao identificador de um cliente."""
        linhas = self.conexao.execute(
            "SELECT mesa_numero, mesa_status, cliente_id, cliente_nome, "
            "cliente_endereco, cliente_telefone, horario, status "
            "FROM reservas WHERE cliente_id = ? ORDER BY mesa_numero",
            (cliente_id,),
        ).fetchall()
        return [self._montar(linha) for linha in linhas]

    def listar(self) -> list[Reserva]:
        """Lista todas as reservas armazenadas ordenadas pelo número da mesa."""
        linhas = self.conexao.execute(
            "SELECT mesa_numero, mesa_status, cliente_id, cliente_nome, "
            "cliente_endereco, cliente_telefone, horario, status "
            "FROM reservas ORDER BY mesa_numero"
        ).fetchall()
        return [self._montar(linha) for linha in linhas]

    def remover(self, numero_mesa: int) -> bool:
        """Remove uma reserva do banco de dados pelo número da mesa.

        Args:
            numero_mesa: Número da mesa cuja reserva será removida.

        Returns:
            ``True`` se a reserva foi removida; ``False`` caso não exista.
        """
        cursor = self.conexao.execute(
            "DELETE FROM reservas WHERE mesa_numero = ?",
            (numero_mesa,),
        )
        self.conexao.commit()
        return cursor.rowcount > 0