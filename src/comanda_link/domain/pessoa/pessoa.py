"""Representação das pessoas do sistema Comanda Link."""


class Pessoa:
    """Classe base que armazena os dados comuns de clientes e funcionários."""

    def __init__(self, id: int, nome: str) -> None:
        """Inicializa uma pessoa com seu identificador e nome.

        Args:
            id: Identificador único da pessoa.
            nome: Nome da pessoa.
        """
        self.id = id
        self.nome = nome
