"""Representação dos clientes do sistema Comanda Link."""

from comanda_link.domain.pessoa.pessoa import Pessoa


class Cliente(Pessoa):
    """Classe que representa um cliente do restaurante."""

    def __init__(
        self,
        id: int,
        nome: str,
        endereco: str,
        telefone: str
    ) -> None:
        """Inicializa um cliente.

        Args:
            id: Identificador único do cliente.
            nome: Nome do cliente.
            endereco: Endereço do cliente.
            telefone: Telefone do cliente.
        """
        super().__init__(id, nome)
        self.endereco = endereco
        self.telefone = telefone
