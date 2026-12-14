from .pagamento import Pagamento

class PagamentoPix(Pagamento):
    def __init__(self, comanda, total, taxa_garcom, porcentagem_taxa: float):
        super().__init__(comanda, total, taxa_garcom)

    def executar(self, total):
        # retorna o valor total pago
        return total * (1 + self.taxa_garcom/100)
