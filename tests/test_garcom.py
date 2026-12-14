"""Testes unitários da classe Garcom."""

import pytest

from comanda_link.domain.funcionario.garcom import Garcom
from comanda_link.domain.funcionario.funcionario import Funcionario
from comanda_link.domain.pessoa.pessoa import Pessoa


@pytest.fixture
def garcom():
    """Cria um garçom para os testes."""
    return Garcom(2, "João")


def test_criar_garcom(garcom):
    """Verifica se o garçom é criado corretamente."""
    assert garcom.id == 2
    assert garcom.nome == "João"


def test_garcom_herda_de_funcionario(garcom):
    """Verifica se Garcom herda de Funcionario."""
    assert isinstance(garcom, Funcionario)


def test_garcom_herda_de_pessoa(garcom):
    """Verifica se Garcom também herda de Pessoa."""
    assert isinstance(garcom, Pessoa)


def test_garcom_herda_atributos(garcom):
    """Verifica se os atributos herdados são armazenados."""
    assert hasattr(garcom, "id")
    assert hasattr(garcom, "nome")
