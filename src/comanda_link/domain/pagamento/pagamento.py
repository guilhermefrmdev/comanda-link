from abc import ABC, abstractmethod

class Pagamento(ABC):
    def __init__(self, comanda, total, taxa_garcom):
        self.comanda = comanda
        self.total = total
        self.taxa_garcom = taxa_garcom

    @abstractmethod
    def pagar(self):
        pass

    @abstractmethod
    def executar(self, total):
        pass

    