from dataclasses import dataclass

@dataclass
class Ingrediente:
    """Define os atributos dos ingredientes."""

    id = int
    nome: str
    valor_unit: float
    quantidade: int = 0