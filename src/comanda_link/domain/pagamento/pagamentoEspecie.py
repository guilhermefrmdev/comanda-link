from .pagamento import Pagamento

class PagamentoEspecie(Pagamento):
    def __init__(self, comanda, total, taxa_garcom, recebido: float, troco: float):
        super().__init__(comanda, total, taxa_garcom)
        self.recebido = recebido
        self.troco = troco

    def executar(self, total):
        # retorna o valor total pago 
        return total * (1 + self.taxa_garcom/100)