"""Testes de criação, consumo e validade dos lotes de pontos."""

from datetime import datetime, timedelta, timezone

import pytest

from comanda_link.domain.fidelidade.lote_pontos import LotePontos


def test_criar_lote_com_pontos_e_validade_validos() -> None:
    """Preserva os dados do lote e rejeita pontos ou validade inválidos."""
    aquisicao = datetime(2026, 12, 14, tzinfo=timezone.utc)
    expiracao = aquisicao + timedelta(days=90)

    lote = LotePontos(1, 200, aquisicao, expiracao)

    assert lote.id == 1
    assert lote.pontos_originais == 200
    assert lote.restante == 200
    assert lote.aquisicao == aquisicao
    assert lote.expiracao == expiracao

    for id_invalido in (0, -1, True):
        with pytest.raises(ValueError):
            LotePontos(id_invalido, 200, aquisicao, expiracao)

    for pontos_invalidos in (0, -1, 1.5, True):
        with pytest.raises(ValueError):
            LotePontos(1, pontos_invalidos, aquisicao, expiracao) # type: ignore

    for expiracao_invalida in (
        aquisicao,
        aquisicao - timedelta(days=1),
        expiracao.replace(tzinfo=None),
    ):
        with pytest.raises(ValueError):
            LotePontos(1, 200, aquisicao, expiracao_invalida)


def test_consumir_pontos_parcialmente_e_ate_zerar() -> None:
    """Reduz o saldo disponível e permite consumir exatamente o restante."""
    aquisicao = datetime(2026, 12, 14, tzinfo=timezone.utc)
    expiracao = aquisicao + timedelta(days=90)
    lote = LotePontos(1, 200, aquisicao, expiracao)

    lote.consumir(150, aquisicao)

    assert lote.restante == 50

    lote.consumir(50, aquisicao)

    assert lote.restante == 0
    assert lote.expirar(expiracao) == 0


def test_consumo_invalido_preserva_saldo() -> None:
    """Rejeita quantidades inválidas e consumo fora da validade sem debitar."""
    aquisicao = datetime(2026, 12, 14, tzinfo=timezone.utc)
    expiracao = aquisicao + timedelta(days=90)
    lote = LotePontos(1, 200, aquisicao, expiracao)

    for quantidade_invalida in (0, -1, 201, 1.5, True):
        with pytest.raises(ValueError):
            lote.consumir(quantidade_invalida, aquisicao) # type: ignore
        assert lote.restante == 200

    for instante_invalido in (
        aquisicao - timedelta(microseconds=1),
        expiracao,
        expiracao + timedelta(days=1),
        aquisicao.replace(tzinfo=None),
    ):
        with pytest.raises(ValueError):
            lote.consumir(1, instante_invalido)
        assert lote.restante == 200

    with pytest.raises(ValueError):
        lote.verificar_expiracao(aquisicao.replace(tzinfo=None))


def test_expirar_no_vencimento_sem_duplicar_perda() -> None:
    """Expira somente o saldo restante no limite da validade, uma única vez."""
    aquisicao = datetime(2026, 12, 14, tzinfo=timezone.utc)
    expiracao = aquisicao + timedelta(days=90)
    lote = LotePontos(1, 200, aquisicao, expiracao)
    lote.consumir(50, aquisicao)
    antes = expiracao - timedelta(microseconds=1)

    assert lote.verificar_expiracao(antes) is False
    assert lote.expirar(antes) == 0
    assert lote.restante == 150

    assert lote.verificar_expiracao(expiracao) is True
    assert lote.expirar(expiracao) == 150
    assert lote.restante == 0

    assert lote.expirar(expiracao) == 0
    assert lote.verificar_expiracao(expiracao + timedelta(days=1)) is True
    assert lote.expirar(expiracao + timedelta(days=1)) == 0
    assert lote.restante == 0
