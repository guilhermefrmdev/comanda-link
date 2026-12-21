"""Repositório responsável pela persistência dos clientes."""

from pathlib import Path
import json

from ..domain.cliente.cliente import Cliente


class ClienteRepository:
    """Gerencia o armazenamento e a recuperação dos clientes."""

    caminho_clientes_json = (
        Path(__file__).resolve().parent.parent
        / "database"
        / "clientes.json"
    )

    def salvarClientes(self, clientes: list[Cliente]) -> None:
        """Salva os clientes no arquivo clientes.json.

        Args:
            clientes: Lista de clientes que será armazenada.
        """
        self.caminho_clientes_json.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        dados = [
            {
                "id": cliente.id,
                "nome": cliente.nome,
                "endereco": cliente.endereco,
                "telefone": cliente.telefone
            }
            for cliente in clientes
        ]

        with open(
            self.caminho_clientes_json,
            "w",
            encoding="utf-8"
        ) as arquivo:
            json.dump(dados, arquivo, indent=2, ensure_ascii=False)

    def carregarClientes(self) -> list[Cliente]:
        """Carrega os clientes armazenados no arquivo JSON.

        Returns:
            Lista de clientes recuperados do arquivo.
        """
        try:
            with open(
                self.caminho_clientes_json,
                "r",
                encoding="utf-8"
            ) as arquivo:
                dados = json.load(arquivo)

        except (FileNotFoundError, json.JSONDecodeError):
            return []

        return [
            Cliente(
                id=d["id"],
                nome=d["nome"],
                endereco=d["endereco"],
                telefone=d["telefone"]
            )
            for d in dados
        ]
