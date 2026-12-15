"""Representação dos funcionários do sistema Comanda Link."""

from comanda_link.domain.pessoa.pessoa import Pessoa


class Funcionario(Pessoa):
    """Classe base que representa um funcionário do restaurante."""

    def __init__(self, id: int, nome: str) -> None:
        """Inicializa um funcionário.

        Args:
            id: Identificador único do funcionário.
            nome: Nome do funcionário.
        """
        super().__init__(id, nome)
