
"""Testes unitários do GarconsRepository."""

import sqlite3

import pytest

from comanda_link.domain.funcionario.garcom import Garcom
from comanda_link.repositories.garcons_repository import GarconsRepository


@pytest.fixture
def repository(tmp_path):
    """Cria um repositório com banco de dados temporário."""
    repo = GarconsRepository()
    repo.caminho_banco_dados = tmp_path / "garcons.db"

    # Cria o banco e a tabela no caminho temporário.
    repo.__init__()

    return repo


@pytest.fixture
def garcons():
    """Cria uma lista de garçons para os testes."""
    return [
        Garcom(1, "Carlos"),
        Garcom(2, "João")
    ]


def test_salvar_garcons(repository, garcons):
    """Verifica se os garçons são salvos no banco de dados."""
    repository.salvarGarcons(garcons)

    with sqlite3.connect(repository.caminho_banco_dados) as conexao:
        dados = conexao.execute(
            "SELECT id, nome FROM garcons ORDER BY id"
        ).fetchall()

    assert len(dados) == 2
    assert dados[0] == (1, "Carlos")
    assert dados[1] == (2, "João")


def test_carregar_garcons(repository, garcons):
    """Verifica se os garçons são carregados corretamente."""
    repository.salvarGarcons(garcons)

    resultado = repository.carregarGarcons()

    assert len(resultado) == 2
    assert isinstance(resultado[0], Garcom)
    assert resultado[0].id == 1
    assert resultado[0].nome == "Carlos"
    assert resultado[1].id == 2
    assert resultado[1].nome == "João"


def test_salvar_e_carregar_garcons(repository, garcons):
    """Verifica a persistência dos dados dos garçons."""
    repository.salvarGarcons(garcons)

    resultado = repository.carregarGarcons()

    assert len(resultado) == len(garcons)
    assert all(
        (a.id, a.nome) == (b.id, b.nome)
        for a, b in zip(resultado, garcons)
    )


def test_carregar_garcons_banco_vazio(repository):
    """Verifica se retorna lista vazia quando não existem garçons."""
    resultado = repository.carregarGarcons()

    assert resultado == []


def test_salvar_garcons_substitui_registros(repository):
    """Verifica se salvar uma nova lista substitui os registros anteriores."""
    repository.salvarGarcons([
        Garcom(1, "Carlos"),
        Garcom(2, "João")
    ])

    repository.salvarGarcons([
        Garcom(3, "Maria")
    ])

    resultado = repository.carregarGarcons()

    assert len(resultado) == 1
    assert resultado[0].id == 3
    assert resultado[0].nome == "Maria"
