"""Tipos de movimentação de uma conta de fidelidade."""

from enum import Enum


class TipoMovFidelidade(Enum):
    """Identifica a operação registrada no histórico da conta."""

    CREDITO = "credito"
    RESGATE = "resgate"
    EXPIRACAO = "expiracao"