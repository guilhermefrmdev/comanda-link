from enum import Enum

class StatusReserva(Enum):
   """Enumera os status que a reserva pode ter."""

   ATIVA = 1
   CANCELADA = 2
   CONCLUIDA = 3