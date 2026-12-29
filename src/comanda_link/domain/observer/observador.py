from abc import ABC, abstractmethod
from comanda_link.enums.TipoEventoEnum import TipoEvento

class Observador(ABC):
    """Interface: todo observador precisa implementar atualizar()."""

    @abstractmethod
    def atualizar(self, evento: TipoEvento, dados: dict) -> None:
        ...