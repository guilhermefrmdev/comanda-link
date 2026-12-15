"""Representação dos garçons do sistema Comanda Link."""

from comanda_link.domain.funcionario.funcionario import Funcionario


class Garcom(Funcionario):
    """Classe que representa um garçom do restaurante."""

    def __init__(self, id: int, nome: str) -> None:
        """Inicializa um garçom.

        Args:
            id: Identificador único do garçom.
            nome: Nome do garçom.
        """
        super().__init__(id, nome)
