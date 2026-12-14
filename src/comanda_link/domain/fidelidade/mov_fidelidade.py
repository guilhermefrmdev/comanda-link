"""Registro imutável das operações de fidelidade."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from .mov_fidelidade_enum import TipoMovFidelidade


@dataclass(frozen=True)
class MovimentacaoFidelidade:
    """Registra uma operação e os lotes envolvidos.

    Attributes:
        id: Identificador do movimento dentro da conta.
        tipo: Natureza da operação.
        quantidade_pontos: Quantidade positiva movimentada.
        data: Instante da operação.
        pagamento_id: Pagamento confirmado; ausente nas expirações.
        valor_cashback: Valor monetário utilizado no resgate.
        alocacoes: Pares de identificador do lote e quantidade movimentada.
    """

    id: int
    tipo: TipoMovFidelidade
    quantidade_pontos: int
    data: datetime
    pagamento_id: int | None
    valor_cashback: Decimal | None
    alocacoes: tuple[tuple[int, int], ...]