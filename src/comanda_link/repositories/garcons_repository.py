
"""Repositório responsável pela persistência dos garçons."""

import sqlite3
from contextlib import closing
from pathlib import Path

from ..domain.funcionario.garcom import Garcom


class GarconsRepository:
    """Gerencia o armazenamento e a recuperação dos garçons."""

    caminho_banco_dados = (
        Path(__file__).resolve().parent.parent
        / "database"
        / "garcons.db"
    )

    def __init__(self) -> None:
        """Inicializa o banco de dados e cria a tabela, se necessário."""
        self.caminho_banco_dados.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with closing(
            sqlite3.connect(self.caminho_banco_dados)
        ) as conexao:
            with conexao:
                conexao.execute("""
                    CREATE TABLE IF NOT EXISTS garcons (
                        id INTEGER PRIMARY KEY,
                        nome TEXT NOT NULL
                    )
                """)

    def salvarGarcons(self, garcons: list[Garcom]) -> None:
        """Salva a lista de garçons no banco de dados."""

        with closing(
            sqlite3.connect(self.caminho_banco_dados)
        ) as conexao:
            with conexao:
                conexao.execute("DELETE FROM garcons")

                conexao.executemany(
                    """
                    INSERT INTO garcons (id, nome)
                    VALUES (?, ?)
                    """,
                    [
                        (garcom.id, garcom.nome)
                        for garcom in garcons
                    ]
                )

    def carregarGarcons(self) -> list[Garcom]:
        """Carrega os garçons armazenados no banco de dados."""

        with closing(
            sqlite3.connect(self.caminho_banco_dados)
        ) as conexao:
            cursor = conexao.execute(
                "SELECT id, nome FROM garcons ORDER BY id"
            )

            dados = cursor.fetchall()

        return [
            Garcom(id=id, nome=nome)
            for id, nome in dados
        ]
