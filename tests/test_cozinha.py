import pytest
from unittest.mock import MagicMock

from comanda_link.domain.cozinha.cozinha import Cozinha
from comanda_link.domain.cozinha.TipoEventoEnum import TipoEvento
from comanda_link.domain.pedido.pedido import Pedido


@pytest.fixture
def cozinha():
    return Cozinha()


@pytest.fixture
def pedido():
    # spec=Pedido faz o mock passar no isinstance(pedido, Pedido)
    return MagicMock(spec=Pedido)


@pytest.fixture
def outro_pedido():
    return MagicMock(spec=Pedido)


# ---------- estado inicial ----------

def test_fila_comeca_vazia(cozinha):
    assert len(cozinha.fila_pedidos) == 0


# ---------- novo_pedido ----------

def test_novo_pedido_na_fila_vazia_adiciona_pedido(cozinha, pedido):
    # Falha enquanto o bug do "if not self.fila_pedidos" existir
    assert cozinha.novo_pedido(pedido) is True
    assert list(cozinha.fila_pedidos) == [pedido]


def test_novo_pedido_mantem_ordem_fifo(cozinha, pedido, outro_pedido):
    cozinha.novo_pedido(pedido)
    cozinha.novo_pedido(outro_pedido)
    assert list(cozinha.fila_pedidos) == [pedido, outro_pedido]


def test_novo_pedido_tipo_invalido_levanta_typeerror(cozinha):
    with pytest.raises(TypeError, match="Tipo de pedido inválido"):
        cozinha.novo_pedido("não sou um pedido")


# ---------- proximo_pedido ----------

def test_proximo_pedido_fila_vazia_retorna_none(cozinha):
    assert cozinha.proximo_pedido() is None


def test_proximo_pedido_remove_e_retorna_o_primeiro(cozinha, pedido, outro_pedido):
    cozinha.fila_pedidos.extend([pedido, outro_pedido])

    assert cozinha.proximo_pedido() is pedido
    assert list(cozinha.fila_pedidos) == [outro_pedido]


# ---------- remove_pedido ----------

def test_remove_pedido_existente(cozinha, pedido, outro_pedido):
    cozinha.fila_pedidos.extend([pedido, outro_pedido])

    assert cozinha.remove_pedido(pedido) is True
    assert list(cozinha.fila_pedidos) == [outro_pedido]


def test_remove_pedido_inexistente_levanta_excecao(cozinha, pedido, outro_pedido):
    cozinha.fila_pedidos.append(outro_pedido)

    with pytest.raises(Exception, match="Pedido não encontrado"):
        cozinha.remove_pedido(pedido)


def test_remove_pedido_fila_vazia_retorna_none(cozinha, pedido):
    assert cozinha.remove_pedido(pedido) is None


def test_remove_pedido_tipo_invalido_levanta_typeerror(cozinha):
    with pytest.raises(TypeError, match="Tipo de pedido inválido"):
        cozinha.remove_pedido(123)


# ---------- atualizar (Observer) ----------

def test_atualizar_pedido_criado_adiciona_na_fila(cozinha, pedido):
    cozinha.atualizar(TipoEvento.PEDIDO_CRIADO, {"pedido": pedido})
    assert list(cozinha.fila_pedidos) == [pedido]


def test_atualizar_pedido_cancelado_remove_da_fila(cozinha, pedido, outro_pedido):
    cozinha.fila_pedidos.extend([pedido, outro_pedido])

    cozinha.atualizar(TipoEvento.PEDIDO_CANCELADO, {"pedido": pedido})

    assert list(cozinha.fila_pedidos) == [outro_pedido]


def test_atualizar_pedido_pronto_avanca_a_fila(cozinha, pedido, outro_pedido):
    cozinha.fila_pedidos.extend([pedido, outro_pedido])

    cozinha.atualizar(TipoEvento.PEDIDO_PRONTO, {"pedido": pedido})

    assert list(cozinha.fila_pedidos) == [outro_pedido]


def test_atualizar_evento_nao_tratado_levanta_valueerror(cozinha, pedido):
    # Só faz sentido se TipoEvento tiver outros membros além dos 3 tratados
    outros = [
        e for e in TipoEvento
        if e not in (
            TipoEvento.PEDIDO_CRIADO,
            TipoEvento.PEDIDO_CANCELADO,
            TipoEvento.PEDIDO_PRONTO,
        )
    ]
    if not outros:
        pytest.skip("TipoEvento não possui eventos além dos tratados")

    with pytest.raises(ValueError, match="Evento não tratado"):
        cozinha.atualizar(outros[0], {"pedido": pedido})


def test_atualizar_evento_invalido_levanta_typeerror(cozinha, pedido):
    with pytest.raises(TypeError, match="Tipo de evento inválido"):
        cozinha.atualizar("PEDIDO_CRIADO", {"pedido": pedido})


def test_atualizar_sem_pedido_nos_dados_levanta_valueerror(cozinha):
    with pytest.raises(ValueError, match="chave 'pedido'"):
        cozinha.atualizar(TipoEvento.PEDIDO_CRIADO, {})


def test_atualizar_com_pedido_de_tipo_errado_levanta_valueerror(cozinha):
    with pytest.raises(ValueError):
        cozinha.atualizar(TipoEvento.PEDIDO_CRIADO, {"pedido": "texto"})


# ---------- integração com o subject (opcional) ----------

def test_cozinha_e_um_observador(cozinha):
    from comanda_link.domain.observer.observador import Observador
    assert isinstance(cozinha, Observador)