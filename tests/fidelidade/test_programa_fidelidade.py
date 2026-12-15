"""Testes das configurações e regras do programa de fidelidade."""

from decimal import Decimal

import pytest

from comanda_link.domain.fidelidade.programa_fidelidade import ProgramaFidelidade


@pytest.fixture
def programa() -> ProgramaFidelidade:
    """Cria um programa com os valores ilustrativos do documento de escopo."""
    return ProgramaFidelidade(
        id=1,
        nome="Fidelidade",
        pontos_por_real=Decimal("1"),
        valor_por_ponto=Decimal("0.05"),
        minimo_pontos_resgate=100,
        validade_pontos_dias=90,
        limite_percentual_cashback=Decimal("20"),
    )


def test_criar_programa_e_rejeitar_configuracoes_invalidas(
    programa: ProgramaFidelidade,
) -> None:
    """Preserva os valores iniciais e rejeita taxas ou quantidades inválidas."""
    assert programa.id == 1
    assert programa.nome == "Fidelidade"
    assert programa.pontos_por_real == Decimal("1")
    assert programa.valor_por_ponto == Decimal("0.05")
    assert programa.minimo_pontos_resgate == 100
    assert programa.validade_pontos_dias == 90
    assert programa.limite_percentual_cashback == Decimal("20")
    assert programa.ativo is True

    programa_inativo = ProgramaFidelidade(
        id=2,
        nome="  Fidelidade VIP  ",
        pontos_por_real=Decimal("1"),
        valor_por_ponto=Decimal("0.05"),
        minimo_pontos_resgate=100,
        validade_pontos_dias=90,
        limite_percentual_cashback=Decimal("100"),
        ativo=False,
    )
    assert programa_inativo.id == 2
    assert programa_inativo.nome == "Fidelidade VIP"
    assert programa_inativo.limite_percentual_cashback == Decimal("100")
    assert programa_inativo.ativo is False

    for id_invalido in (0, -1, True, 1.5, "1"):
        with pytest.raises(ValueError, match="identificador"):
            ProgramaFidelidade(id_invalido, "Fidelidade", Decimal("1"), Decimal("0.05"), 100, 90, Decimal("20")) # type: ignore

    for nome_invalido in ("", "   ", 123, None):
        with pytest.raises(ValueError, match="nome"):
            ProgramaFidelidade(1, nome_invalido, Decimal("1"), Decimal("0.05"), 100, 90, Decimal("20")) # type: ignore
    for ativo_invalido in (1, 0, "True", None):
        with pytest.raises(ValueError, match="booleano"):
            ProgramaFidelidade(
                1,
                "Fidelidade",
                Decimal("1"),
                Decimal("0.05"),
                100,
                90,
                Decimal("20"),
                ativo=ativo_invalido, # type: ignore
            )

    for taxa in (Decimal("0"), Decimal("-1"), Decimal("NaN"), Decimal("Infinity"), 1.0):
        with pytest.raises(ValueError, match="finitos e positivos"):
            ProgramaFidelidade(1, "Fidelidade", taxa, Decimal("0.05"), 100, 90, Decimal("20")) # type: ignore
        with pytest.raises(ValueError, match="finitos e positivos"):
            ProgramaFidelidade(1, "Fidelidade", Decimal("1"), taxa, 100, 90, Decimal("20")) # type: ignore
        with pytest.raises(ValueError, match="finitos e positivos"):
            ProgramaFidelidade(1, "Fidelidade", Decimal("1"), Decimal("0.05"), 100, 90, taxa) # type: ignore

    for quantidade in (0, -1, True, False, 1.5):
        with pytest.raises(ValueError, match="inteiros positivos"):
            ProgramaFidelidade(1, "Fidelidade", Decimal("1"), Decimal("0.05"), quantidade, 90, Decimal("20")) # type: ignore
        with pytest.raises(ValueError, match="inteiros positivos"):
            ProgramaFidelidade(1, "Fidelidade", Decimal("1"), Decimal("0.05"), 100, quantidade, Decimal("20")) # type: ignore

    with pytest.raises(ValueError, match="ultrapassar 100"):
        ProgramaFidelidade(1, "Fidelidade", Decimal("1"), Decimal("0.05"), 100, 90, Decimal("101"))


def test_calculos_com_truncamento_e_decimal(programa: ProgramaFidelidade) -> None:
    """Calcula pontos e valores monetários sem arredondar frações para cima."""
    assert programa.calcular_pontos(Decimal("112.99")) == 112
    assert programa.calcular_pontos(Decimal("0")) == 0
    assert programa.calcular_pontos(Decimal("-0")) == 0
    assert programa.calcular_cashback(150) == Decimal("7.50")
    assert programa.calcular_cashback(0) == Decimal("0.00")
    assert programa.calcular_limite(Decimal("120.04")) == Decimal("24.00")
    assert programa.calcular_limite(Decimal("0")) == Decimal("0.00")

    limite_zero_negativo = programa.calcular_limite(Decimal("-0"))
    assert limite_zero_negativo == Decimal("0.00")
    assert not limite_zero_negativo.is_signed()

    programa.atualizar_configuracoes(Decimal("1.5"), Decimal("0.059"), 100, 90, Decimal("20"))
    assert programa.calcular_pontos(Decimal("3.33")) == 4
    assert programa.calcular_cashback(1) == Decimal("0.05")

    for base in (Decimal("-1"), Decimal("NaN"), Decimal("Infinity"), 10.0):
        with pytest.raises(ValueError, match="base"):
            programa.calcular_pontos(base) # type: ignore
        with pytest.raises(ValueError, match="base"):
            programa.calcular_limite(base) # type: ignore

    for pontos in (-1, True, False, 1.5, "10"):
        with pytest.raises(ValueError, match="pontos"):
            programa.calcular_cashback(pontos) # type: ignore


def test_validar_resgate_por_minimo_saldo_limite_e_estado(
    programa: ProgramaFidelidade,
) -> None:
    """Autoriza resgates válidos e rejeita os que violam as regras vigentes."""
    assert programa.validar_resgate(150, 200, Decimal("120")) == Decimal("7.50")
    assert programa.validar_resgate(100, 100, Decimal("25")) == Decimal("5.00")

    for pontos, saldo, base, erro in (
        (99, 200, Decimal("120"), "mínimo"),
        (201, 200, Decimal("120"), "Saldo insuficiente"),
        (500, 500, Decimal("120"), "limite"),
        (100, 100, Decimal("0"), "limite"),
    ):
        with pytest.raises(ValueError, match=erro):
            programa.validar_resgate(pontos, saldo, base)

    for saldo_invalido in (-1, True, False, 1.5, "100"):
        with pytest.raises(ValueError, match="saldo"):
            programa.validar_resgate(100, saldo_invalido, Decimal("120")) # type: ignore

    for pontos_invalidos in (-1, True, 1.5):
        with pytest.raises(ValueError, match="pontos"):
            programa.validar_resgate(pontos_invalidos, 100, Decimal("120")) # type: ignore

    for base_invalida in (Decimal("-1"), 10.0):
        with pytest.raises(ValueError, match="base"):
            programa.validar_resgate(100, 100, base_invalida) # type: ignore

    programa.desabilitar()
    assert programa.ativo is False
    with pytest.raises(ValueError, match="inativo"):
        programa.validar_resgate(100, 100, Decimal("25"))

    programa.habilitar()
    assert programa.ativo is True
    assert programa.validar_resgate(100, 100, Decimal("25")) == Decimal("5.00")

    programa.atualizar_configuracoes(Decimal("1"), Decimal("0.00001"), 100, 90, Decimal("20"))
    with pytest.raises(ValueError, match="Cashback nulo"):
        programa.validar_resgate(100, 100, Decimal("120"))


def test_validar_credito_respeita_estado_e_base(programa: ProgramaFidelidade) -> None:
    """Autoriza créditos somente quando o programa está ativo e a base é válida."""
    assert programa.validar_credito(Decimal("112.99")) == 112
    assert programa.validar_credito(Decimal("0")) == 0

    programa.desabilitar()
    assert programa.ativo is False
    with pytest.raises(ValueError, match="inativo"):
        programa.validar_credito(Decimal("100"))
    assert programa.calcular_pontos(Decimal("100")) == 100

    programa.habilitar()
    assert programa.validar_credito(Decimal("100")) == 100

    for base_invalida in (Decimal("-1"), Decimal("NaN"), 10.0):
        with pytest.raises(ValueError, match="base"):
            programa.validar_credito(base_invalida) # type: ignore


def test_atualizar_regras_sem_alteracao_parcial(programa: ProgramaFidelidade) -> None:
    """Aplica novas regras e preserva todas elas quando uma atualização falha."""
    programa.atualizar_configuracoes(Decimal("2"), Decimal("0.10"), 50, 30, Decimal("10"))

    assert programa.pontos_por_real == Decimal("2")
    assert programa.valor_por_ponto == Decimal("0.10")
    assert programa.minimo_pontos_resgate == 50
    assert programa.validade_pontos_dias == 30
    assert programa.limite_percentual_cashback == Decimal("10")
    assert programa.calcular_pontos(Decimal("10")) == 20
    assert programa.validar_resgate(50, 50, Decimal("50")) == Decimal("5.00")

    with pytest.raises(ValueError, match="inteiros positivos"):
        programa.atualizar_configuracoes(Decimal("3"), Decimal("0.20"), 25, 0, Decimal("50"))

    with pytest.raises(ValueError, match="ultrapassar 100"):
        programa.atualizar_configuracoes(Decimal("3"), Decimal("0.20"), 25, 30, Decimal("101"))

    assert programa.pontos_por_real == Decimal("2")
    assert programa.valor_por_ponto == Decimal("0.10")
    assert programa.minimo_pontos_resgate == 50
    assert programa.validade_pontos_dias == 30
    assert programa.limite_percentual_cashback == Decimal("10")
