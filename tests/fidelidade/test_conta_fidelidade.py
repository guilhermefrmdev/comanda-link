"""Testes de crédito, resgate, expiração e validações da conta de fidelidade."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from comanda_link.domain.fidelidade.conta_fidelidade import ContaFidelidade
from comanda_link.domain.fidelidade.mov_fidelidade_enum import TipoMovFidelidade
from comanda_link.domain.fidelidade.programa_fidelidade import ProgramaFidelidade


@pytest.fixture
def conta() -> ContaFidelidade:
    """Cria uma conta com os valores ilustrativos do documento de escopo."""
    programa = ProgramaFidelidade(
        id=1,
        nome="Fidelidade",
        pontos_por_real=Decimal("1"),
        valor_por_ponto=Decimal("0.05"),
        minimo_pontos_resgate=100,
        validade_pontos_dias=90,
        limite_percentual_cashback=Decimal("20"),
    )
    return ContaFidelidade(1, 10, programa, datetime(2026, 12, 14, tzinfo=timezone.utc))


def test_creditar_e_registrar_historico_sem_duplicidade(conta: ContaFidelidade) -> None:
    """Reproduz as compras do exemplo e rejeita repetições de cada operação."""
    agora = conta.data_criacao
    assert conta.id == 1
    assert conta.cliente_id == 10
    assert conta.consultar_saldo(agora) == 0
    assert conta.consultar_historico(agora) == ()

    lote = conta.creditar(conta.programa.validar_credito(Decimal("200")), 1, agora)
    assert lote.restante == 200
    assert lote.expiracao == agora + timedelta(days=90)
    historico = conta.consultar_historico(agora)
    assert isinstance(historico, tuple)
    assert historico[0].tipo is TipoMovFidelidade.CREDITO
    assert historico[0].pagamento_id == 1
    assert historico[0].alocacoes == ((lote.id, 200),)

    with pytest.raises(ValueError):
        conta.creditar(200, 1, agora)

    cashback = conta.programa.validar_resgate(150, conta.consultar_saldo(agora), Decimal("120"))
    movimento = conta.resgatar(150, cashback, 2, agora)
    assert movimento.valor_cashback == Decimal("7.50")
    assert movimento.alocacoes == ((lote.id, 150),)
    with pytest.raises(ValueError):
        conta.resgatar(150, cashback, 2, agora)

    pontos = conta.programa.validar_credito(Decimal("120") - cashback)
    conta.creditar(pontos, 2, agora)
    assert conta.consultar_saldo(agora) == 162
    assert len(conta.consultar_historico(agora)) == 3
    assert len(conta.consultar_lotes(agora)) == 2
    assert len(historico) == 1


def test_resgatar_por_validade_aquisicao_e_id(conta: ContaFidelidade) -> None:
    """Consome por FEFO e usa aquisição e ID para desempatar vencimentos."""
    agora = conta.data_criacao
    primeiro = conta.creditar(100, 1, agora)
    depois = agora + timedelta(days=1)
    conta.programa.atualizar_configuracoes(
        Decimal("1"), Decimal("0.05"), 100, 89, Decimal("20")
    )
    segundo = conta.creditar(100, 2, depois)
    terceiro = conta.creditar(100, 3, depois)
    conta.programa.atualizar_configuracoes(
        Decimal("1"), Decimal("0.05"), 100, 10, Decimal("20")
    )
    quarto = conta.creditar(100, 4, depois)
    assert primeiro.expiracao == segundo.expiracao == terceiro.expiracao
    assert quarto.expiracao < primeiro.expiracao

    cashback = conta.programa.validar_resgate(350, 400, Decimal("100"))
    movimento = conta.resgatar(350, cashback, 5, depois)

    assert movimento.tipo is TipoMovFidelidade.RESGATE
    assert movimento.quantidade_pontos == 350
    assert movimento.alocacoes == (
        (quarto.id, 100), (primeiro.id, 100), (segundo.id, 100), (terceiro.id, 50)
    )
    assert conta.consultar_saldo(depois) == 50
    assert conta.consultar_saldo(quarto.expiracao) == 50
    assert len(conta.consultar_historico(quarto.expiracao)) == 5


def test_expirar_saldo_uma_vez_mesmo_com_programa_inativo(conta: ContaFidelidade) -> None:
    """Expira no vencimento somente o restante e mantém o histórico consistente."""
    agora = conta.data_criacao
    lote = conta.creditar(200, 1, agora)
    conta.resgatar(100, Decimal("5.00"), 2, agora)
    conta.programa.desabilitar()

    with pytest.raises(ValueError):
        conta.creditar(100, 3, agora)
    with pytest.raises(ValueError):
        conta.resgatar(100, Decimal("5.00"), 3, agora)
    assert conta.consultar_saldo(lote.expiracao - timedelta(microseconds=1)) == 100

    historico = conta.consultar_historico(lote.expiracao)
    assert len(historico) == 3
    expiracao = historico[-1]
    assert expiracao.tipo is TipoMovFidelidade.EXPIRACAO
    assert expiracao.quantidade_pontos == 100
    assert expiracao.pagamento_id is None
    assert expiracao.valor_cashback is None
    assert expiracao.alocacoes == ((lote.id, 100),)
    assert conta.consultar_saldo(lote.expiracao) == 0
    assert conta.consultar_historico(lote.expiracao + timedelta(days=1)) == historico


def test_operacoes_invalidas_preservam_saldo_e_historico(conta: ContaFidelidade) -> None:
    """Rejeita dados inválidos e resgates sem saldo sem debitar pontos."""
    agora = conta.data_criacao
    for identificador in (0, -1, True):
        with pytest.raises(ValueError):
            ContaFidelidade(identificador, 10, conta.programa, agora)
        with pytest.raises(ValueError):
            ContaFidelidade(1, identificador, conta.programa, agora)

    conta.creditar(200, 1, agora)
    historico = conta.consultar_historico(agora)
    for pontos in (0, -1, True, 1.5):
        with pytest.raises(ValueError):
            conta.creditar(pontos, 2, agora) # type: ignore
    for pagamento_id in (0, -1, True):
        with pytest.raises(ValueError):
            conta.creditar(100, pagamento_id, agora)

    for pontos, cashback in (
        (99, Decimal("4.95")),
        (201, Decimal("10.05")),
        (100, Decimal("6.00")),
        (100, Decimal("NaN")),
        (100, Decimal("Infinity")),
        (100, Decimal("0")),
        (100, 5.0),
        (True, Decimal("0.05")),
    ):
        with pytest.raises(ValueError):
            conta.resgatar(pontos, cashback, 2, agora) # type: ignore

    with pytest.raises(ValueError):
        conta.resgatar(100, Decimal("5"), 1, agora)
    with pytest.raises(ValueError):
        conta.creditar(100, 2, agora - timedelta(seconds=1))
    with pytest.raises(ValueError):
        conta.consultar_saldo(agora.replace(tzinfo=None))

    assert conta.consultar_saldo(agora) == 200
    assert conta.consultar_historico(agora) == historico

    vencimento = agora + timedelta(days=90)
    with pytest.raises(ValueError):
        conta.resgatar(100, Decimal("5"), 2, vencimento)
    assert conta.consultar_saldo(vencimento) == 0
    assert [mov.tipo for mov in conta.consultar_historico(vencimento)] == [
        TipoMovFidelidade.CREDITO, TipoMovFidelidade.EXPIRACAO
    ]
