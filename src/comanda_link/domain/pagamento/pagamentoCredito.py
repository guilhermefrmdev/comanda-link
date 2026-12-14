from .pagamento import Pagamento

class PagamentoCredito(Pagamento):
    def __init__(self, comanda, total, taxa_garcom, porcentagem_taxa: float):
        super().__init__(comanda, total, taxa_garcom)
        self.porcentagem_taxa = porcentagem_taxa
        self.valor_taxa = total * self.porcentagem_taxa / 100

    @property
    def porcentagem_taxa(self):
        return self.porcentagem_taxa

    @porcentagem_taxa.setter
    def porcentagem_taxa(self, nova_taxa):
        if not isinstance(nova_taxa, float):
            raise TypeError("Tipo de taxa de crédito inválido")

        if nova_taxa < 0 or nova_taxa > 100:
            raise ValueError("Valor de taxa de crédito inválido")

        self.porcentagem_taxa = nova_taxa

    def executar(self, total):
        # retorna o valor total pago
        return total * (1 + self.taxa_garcom/100) + self.valor_taxa
