"""Testes unitários da classe Cliente."""

import pytest

from comanda_link.domain.cliente.cliente import Cliente
from comanda_link.domain.pessoa.pessoa import Pessoa


@pytest.fixture
def cliente():
    """Cria um cliente para os testes."""
    return Cliente(
        3,
        "Maria",
        "Rua Central, 100",
        "(88) 99999-9999"
    )


def test_criar_cliente(cliente):
    """Verifica se o cliente é criado corretamente."""
    assert cliente.id == 3
    assert cliente.nome == "Maria"
    assert cliente.endereco == "Rua Central, 100"
    assert cliente.telefone == "(88) 99999-9999"


def test_cliente_herda_de_pessoa(cliente):
    """Verifica se Cliente herda de Pessoa."""
    assert isinstance(cliente, Pessoa)


def test_cliente_herda_atributos_de_pessoa(cliente):
    """Verifica se os atributos herdados são armazenados."""
    assert hasattr(cliente, "id")
    assert hasattr(cliente, "nome")
