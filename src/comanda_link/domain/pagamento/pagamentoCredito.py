from .pagamento import Pagamento

class PagamentoCredito(Pagamento):
    def __init__(self, comanda, total, taxa_garcom, porcentagem_taxa: float):
        super().__init__(comanda, total, taxa_garcom)
        self.porcentagem_taxa = porcentagem_taxa
        self.valor_taxa = total * self.porcentagem_taxa / 100

    def executar(self, total):
        # retorna o valor total pago
        return total * (1 + self.taxa_garcom/100) + self.valor_taxa
