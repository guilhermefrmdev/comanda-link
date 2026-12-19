class Ingrediente:
    """Define os atributos dos ingredientes."""
    
    def __init__(self, id: int, nome: str, valor_unit: float, quantidade: int):
        self.id = id
        self.nome = nome
        self.valor_unit = valor_unit
        self.quantidade = quantidade