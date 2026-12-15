"""Repositório responsável pela persistência das mesas."""

from pathlib import Path
import sqlite3

from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.mesa.statusMesaEnum import StatusMesa

CAMINHO_PADRAO = Path(__file__).resolve().parent.parent / "database" / "database.db"


class MesaRepository:
    """Gerencia o armazenamento e a recuperação das mesas no SQLite."""

    def __init__(self, caminho_db: Path | str = CAMINHO_PADRAO) -> None:
        """Inicializa a conexão com o banco e garante a existência da tabela.

        Args:
            caminho_db: Caminho para o arquivo SQLite ou ``":memory:"``.
        """
        self.conexao = sqlite3.connect(caminho_db)
        self.conexao.execute(
            "CREATE TABLE IF NOT EXISTS mesas ("
            "numero INTEGER PRIMARY KEY, status INTEGER NOT NULL)"
        )
        self.conexao.commit()

    def salvar(self, mesa: Mesa) -> None:
        """Salva ou atualiza uma mesa no banco de dados."""

        if not isinstance(mesa, Mesa):
            raise ValueError("Mesa não reconhecida!")

        self.conexao.execute(
            "INSERT OR REPLACE INTO mesas VALUES (?, ?)",
            (mesa.numero, mesa.status.value),
        )
        self.conexao.commit()

    def buscar_por_numero(self, numero: int) -> Mesa | None:
        """Busca uma mesa pelo número identificador."""
        linha = self.conexao.execute(
            "SELECT numero, status FROM mesas WHERE numero = ?",
            (numero,),
        ).fetchone()
        if linha is None:
            return None

        num, status = linha
        return Mesa(num, StatusMesa(status))

    def listar(self) -> list[Mesa]:
        """Lista todas as mesas armazenadas ordenadas pelo número."""
        
        linhas = self.conexao.execute(
            "SELECT numero, status FROM mesas ORDER BY numero"
        ).fetchall()
        return [Mesa(num, StatusMesa(status)) for num, status in linhas]

    def remover(self, numero: int) -> bool:
        """Remove uma mesa do banco de dados pelo número.

        Args:
            numero: Número da mesa a ser removida.

        Returns:
            ``True`` se a mesa foi removida; ``False`` caso não exista.
        """
        cursor = self.conexao.execute(
            "DELETE FROM mesas WHERE numero = ?",
            (numero,),
        )
        self.conexao.commit()
        return cursor.rowcount > 0
