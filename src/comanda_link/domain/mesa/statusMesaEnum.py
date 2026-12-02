from enum import Enum

#ENUMERA OS STATUS QUE A MESA PODE TER.
class StatusMesa(Enum):
    DISPONIVEL = 1
    EM_USO = 2
    RESERVADA = 3