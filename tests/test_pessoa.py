import pytest
from comanda_link.domain.pessoa.pessoa import Pessoa


@pytest.fixture
def pessoa():
    """Cria uma pessoa fictícia para os testes."""
    return Pessoa(1, "João Silva")


def test_criar_pessoa(pessoa):
    """Verifica se a pessoa é criada com os dados corretos."""
    assert pessoa.id == 1
    assert pessoa.nome == "João Silva"


def test_alterar_atributos_pessoa(pessoa):
    """Verifica se os atributos da pessoa podem ser alterados."""
    pessoa.id = 2
    pessoa.nome = "Maria Silva"

    assert pessoa.id == 2
    assert pessoa.nome == "Maria Silva"
