from abc import ABC, abstractmethod

class Observador(ABC):
    """Interface: todo observador precisa implementar atualizar()."""

    @abstractmethod
    def atualizar(self, evento: str, dados: dict) -> None:
        ...