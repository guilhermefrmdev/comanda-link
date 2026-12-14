from abc import ABC, abstractmethod

class Pagamento(ABC):
    def __init__(self, comanda, total: float, taxa_garcom: float):
        self.comanda = comanda
        self.total = total
        self.taxa_garcom = taxa_garcom

    @property
    def taxa_garcom(self):
        return self.taxa_garcom

    @taxa_garcom.setter
    def taxa_garcom(self, nova_taxa):
        if not isinstance(nova_taxa, float):
            raise TypeError("Tipo de taxa inválido")

        if nova_taxa < 0 or nova_taxa > 100:
            raise ValueError("Valor de taxa inválido")

        self.taxa_garcom = nova_taxa
        
    @abstractmethod
    def executar(self, total):
        pass

    def pagar(self):
        # definir status de comanda para "PAGA" após pagamento
        pass
    