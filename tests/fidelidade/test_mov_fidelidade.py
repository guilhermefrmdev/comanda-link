"""Testes dos registros imutáveis de movimentação de fidelidade."""

from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from decimal import Decimal

import pytest

from comanda_link.domain.fidelidade.mov_fidelidade import MovimentacaoFidelidade
from comanda_link.domain.fidelidade.mov_fidelidade_enum import TipoMovFidelidade


def test_registrar_credito() -> None:
    """Preserva os dados do crédito e a referência ao pagamento e ao lote."""
    data = datetime(2026, 12, 14, tzinfo=timezone.utc)

    movimento = MovimentacaoFidelidade(
        id=1,
        tipo=TipoMovFidelidade.CREDITO,
        quantidade_pontos=200,
        data=data,
        pagamento_id=10,
        valor_cashback=None,
        alocacoes=((1, 200),),
    )

    assert movimento.id == 1
    assert movimento.tipo is TipoMovFidelidade.CREDITO
    assert movimento.quantidade_pontos == 200
    assert movimento.data == data
    assert movimento.pagamento_id == 10
    assert movimento.valor_cashback is None
    assert movimento.alocacoes == ((1, 200),)


def test_registrar_resgate_com_cashback_e_multiplos_lotes() -> None:
    """Preserva o cashback em Decimal e os pontos consumidos de cada lote."""
    movimento = MovimentacaoFidelidade(
        id=2,
        tipo=TipoMovFidelidade.RESGATE,
        quantidade_pontos=150,
        data=datetime(2026, 12, 14, tzinfo=timezone.utc),
        pagamento_id=11,
        valor_cashback=Decimal("7.50"),
        alocacoes=((1, 100), (2, 50)),
    )

    assert movimento.tipo is TipoMovFidelidade.RESGATE
    assert movimento.quantidade_pontos == 150
    assert movimento.pagamento_id == 11
    assert isinstance(movimento.valor_cashback, Decimal)
    assert movimento.valor_cashback == Decimal("7.50")
    assert movimento.alocacoes == ((1, 100), (2, 50))


def test_registrar_expiracao_sem_pagamento_ou_cashback() -> None:
    """Registra a perda de pontos sem associá-la a uma compra ou desconto."""
    movimento = MovimentacaoFidelidade(
        id=3,
        tipo=TipoMovFidelidade.EXPIRACAO,
        quantidade_pontos=50,
        data=datetime(2027, 3, 14, tzinfo=timezone.utc),
        pagamento_id=None,
        valor_cashback=None,
        alocacoes=((2, 50),),
    )

    assert movimento.tipo is TipoMovFidelidade.EXPIRACAO
    assert movimento.quantidade_pontos == 50
    assert movimento.pagamento_id is None
    assert movimento.valor_cashback is None
    assert movimento.alocacoes == ((2, 50),)


def test_movimentacao_imutavel() -> None:
    """Impede alterar os pontos ou as alocações de um registro já criado."""
    movimento = MovimentacaoFidelidade(
        id=1,
        tipo=TipoMovFidelidade.CREDITO,
        quantidade_pontos=200,
        data=datetime(2026, 12, 14, tzinfo=timezone.utc),
        pagamento_id=10,
        valor_cashback=None,
        alocacoes=((1, 200),),
    )

    with pytest.raises(FrozenInstanceError):
        movimento.quantidade_pontos = 999 # type: ignore

    with pytest.raises(FrozenInstanceError):
        movimento.alocacoes = ((1, 999),) # type: ignore
    with pytest.raises(TypeError):
        movimento.alocacoes[0][1] = 999 # type: ignore

    assert movimento.quantidade_pontos == 200
    assert movimento.alocacoes == ((1, 200),)


def test_rejeitar_movimentacao_invalida() -> None:
    """Rejeita inconsistências de identificador, alocações, pagamento ou cashback."""
    data = datetime(2026, 12, 14, tzinfo=timezone.utc)

    with pytest.raises(ValueError):
        MovimentacaoFidelidade(0, TipoMovFidelidade.CREDITO, 100, data, 1, None, ((1, 100),))
    with pytest.raises(ValueError):
        MovimentacaoFidelidade(1, TipoMovFidelidade.CREDITO, 100, data, 1, None, ((1, 50),))
    with pytest.raises(ValueError):
        MovimentacaoFidelidade(1, TipoMovFidelidade.CREDITO, 100, data, None, None, ((1, 100),))
    with pytest.raises(ValueError):
        MovimentacaoFidelidade(
            1, TipoMovFidelidade.CREDITO, 100, data, 1, Decimal("5.00"), ((1, 100),)
        )
    with pytest.raises(ValueError):
        MovimentacaoFidelidade(1, TipoMovFidelidade.RESGATE, 100, data, 1, Decimal("0"), ((1, 100),))
    with pytest.raises(ValueError):
        MovimentacaoFidelidade(1, TipoMovFidelidade.EXPIRACAO, 100, data, 1, None, ((1, 100),))
