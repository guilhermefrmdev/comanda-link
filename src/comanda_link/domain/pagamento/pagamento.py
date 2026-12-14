from abc import ABC, abstractmethod

class Pagamento(ABC):
    def __init__(self, comanda, total: float, taxa_garcom: float):
        self.comanda = comanda
        self.total = total
        self.taxa_garcom = taxa_garcom

    @abstractmethod
    def executar(self, total):
        pass

    def pagar(self):
        # definir status de comanda para "PAGA" após pagamento
        pass
    