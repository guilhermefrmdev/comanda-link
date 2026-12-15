"""Registro imutável das operações de fidelidade."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from ...enums.mov_fidelidade_enum import TipoMovFidelidade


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

    def __post_init__(self) -> None:
        """Valida as invariantes do registro após a inicialização."""
        if type(self.id) is not int or self.id <= 0:
            raise ValueError("O identificador do movimento deve ser um inteiro positivo.")
        
        if not isinstance(self.tipo, TipoMovFidelidade):
            raise ValueError("O tipo de movimentação é inválido.")
        
        if type(self.quantidade_pontos) is not int or self.quantidade_pontos <= 0:
            raise ValueError("A quantidade de pontos deve ser um inteiro positivo.")
        
        if not isinstance(self.data, datetime):
            raise ValueError("A data da movimentação deve ser um datetime.")
        
        if not isinstance(self.alocacoes, tuple) or not self.alocacoes:
            raise ValueError("As alocações devem formar uma tupla não vazia.")

        total_alocado = 0
        for alocacao in self.alocacoes:
            if not isinstance(alocacao, tuple) or len(alocacao) != 2:
                raise ValueError("Cada alocação deve ser um par (lote_id, quantidade).")
            
            lote_id, qtd = alocacao
            if type(lote_id) is not int or lote_id <= 0 or type(qtd) is not int or qtd <= 0:
                raise ValueError("Lote e quantidade da alocação devem ser inteiros positivos.")
            
            total_alocado += qtd
        if total_alocado != self.quantidade_pontos:
            raise ValueError("A soma das alocações deve igualar a quantidade movimentada.")
        

        if self.tipo is TipoMovFidelidade.EXPIRACAO:
            if self.pagamento_id is not None or self.valor_cashback is not None:
                raise ValueError("Expirações não possuem pagamento nem cashback.")
        else:
            if type(self.pagamento_id) is not int or self.pagamento_id <= 0:
                raise ValueError("Créditos e resgates exigem um pagamento_id positivo.")
            
            if self.tipo is TipoMovFidelidade.CREDITO and self.valor_cashback is not None:
                raise ValueError("Créditos não possuem valor_cashback.")
            
            if self.tipo is TipoMovFidelidade.RESGATE and (
                not isinstance(self.valor_cashback, Decimal)
                or not self.valor_cashback.is_finite()
                or self.valor_cashback <= 0
            ):
                raise ValueError("Resgates exigem valor_cashback Decimal finito e positivo.")