from .pagamento import Pagamento

class PagamentoEspecie(Pagamento):
    def __init__(self, comanda, total, taxa_garcom, recebido: float, troco: float):
        super().__init__(comanda, total, taxa_garcom)
        self.recebido = recebido
        self.troco = troco

    @property
    def recebido(self):
        return self.recebido

    @recebido.setter
    def recebido(self, valor):
        if not isinstance(valor, float):
            raise TypeError("Tipo de valor recebido inválido")

        if valor < 0:
            raise ValueError("Valor recebido inválido")

        self.recebido = valor

    @property
    def troco(self):
        return self.troco

    @troco.setter
    def troco(self, valor):
        if not isinstance(valor, float):
            raise TypeError("Tipo de valor de troco inválido")

        if valor < 0:
            raise ValueError("Valor de troco inválido")

        self.troco = valor
    
    def executar(self, total):
        # retorna o valor total pago 
        return total * (1 + self.taxa_garcom/100)