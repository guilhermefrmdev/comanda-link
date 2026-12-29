from enum import Enum

class StatusComanda(Enum):
    """
    Enum da classe Comanda. Define os status: ABERTA; FECHADA; PAGA E CANCELADA
    """
    ABERTA = 1
    FECHADA = 2
    PAGA = 3
    CANCELADA = 4