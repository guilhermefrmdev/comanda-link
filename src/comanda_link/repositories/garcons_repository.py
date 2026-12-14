
"""Repositório responsável pela persistência dos garçons."""

from pathlib import Path
import json

from ..domain.funcionario.garcom import Garcom


class GarconsRepository:
    """Gerencia o armazenamento e a recuperação dos garçons."""

    caminho_garcons_json = (
        Path(__file__).resolve().parent.parent
        / "database"
        / "garcons.json"
    )

    def salvarGarcons(self, garcons: list[Garcom]) -> None:
        """Salva os garçons no arquivo garcons.json.

        Args:
            garcons: Lista de garçons que será armazenada.
        """
        self.caminho_garcons_json.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        dados = [
            {
                "id": garcom.id,
                "nome": garcom.nome
            }
            for garcom in garcons
        ]

        with open(
            self.caminho_garcons_json,
            "w",
            encoding="utf-8"
        ) as arquivo:
            json.dump(dados, arquivo, indent=2, ensure_ascii=False)

    def carregarGarcons(self) -> list[Garcom]:
        """Carrega os garçons armazenados no arquivo JSON.

        Returns:
            Lista de garçons recuperados do arquivo.
        """
        try:
            with open(
                self.caminho_garcons_json,
                "r",
                encoding="utf-8"
            ) as arquivo:
                dados = json.load(arquivo)

        except (FileNotFoundError, json.JSONDecodeError):
            return []

        return [
            Garcom(
                id=d["id"],
                nome=d["nome"]
            )
            for d in dados
        ]
