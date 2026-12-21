"""Testes unitários da classe Funcionario."""

import pytest

from comanda_link.domain.funcionario.funcionario import Funcionario
from comanda_link.domain.pessoa.pessoa import Pessoa


@pytest.fixture
def funcionario():
    """Cria um funcionário para os testes."""
    return Funcionario(1, "Carlos")


def test_criar_funcionario(funcionario):
    """Verifica se o funcionário é criado corretamente."""
    assert funcionario.id == 1
    assert funcionario.nome == "Carlos"


def test_funcionario_herda_de_pessoa(funcionario):
    """Verifica se Funcionario herda de Pessoa."""
    assert isinstance(funcionario, Pessoa)
    assert isinstance(funcionario, Funcionario)


def test_funcionario_herda_atributos_de_pessoa(funcionario):
    """Verifica se os atributos herdados são armazenados."""
    assert hasattr(funcionario, "id")
    assert hasattr(funcionario, "nome")
