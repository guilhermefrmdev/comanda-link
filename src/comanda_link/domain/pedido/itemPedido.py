class ItemPedido:
    def __init__(self, produto, quantidade: int, preco_unitario: float):
        if quantidade <= 0:
            raise ValueError("Quantidade deve ser maior que zero!")
        if preco_unitario < 0:
            raise ValueError("Preço unitário não pode ser negativo!")
        self.produto = produto
        self.quantidade = quantidade
        self.preco_unitario = preco_unitario

    #CALCULA O SUBTOTAL DO ITEM (QUANTIDADE x PREÇO UNITÁRIO).
    def subtotal(self):
        return self.quantidade * self.preco_unitario