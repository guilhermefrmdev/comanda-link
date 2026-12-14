"""Testes unitários do GarconsRepository."""

import json
import pytest

from comanda_link.domain.funcionario.garcom import Garcom
from comanda_link.repositories.garcons_repository import GarconsRepository


@pytest.fixture
def repository(tmp_path):
    """Cria um repositório com arquivo temporário."""
    repo = GarconsRepository()
    repo.caminho_garcons_json = tmp_path / "garcons.json"
    return repo


@pytest.fixture
def garcons():
    """Cria uma lista de garçons para os testes."""
    return [
        Garcom(1, "Carlos"),
        Garcom(2, "João")
    ]


def test_salvar_garcons(repository, garcons):
    """Verifica se os garçons são salvos no arquivo JSON."""
    repository.salvarGarcons(garcons)

    assert repository.caminho_garcons_json.exists()

    with open(
        repository.caminho_garcons_json,
        "r",
        encoding="utf-8"
    ) as arquivo:
        dados = json.load(arquivo)

    assert len(dados) == 2
    assert dados[0]["nome"] == "Carlos"
    assert dados[1]["nome"] == "João"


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

    assert resultado == garcons or (
        len(resultado) == len(garcons)
        and all(
            (a.id, a.nome) == (b.id, b.nome)
            for a, b in zip(resultado, garcons)
        )
    )


def test_carregar_garcons_arquivo_inexistente(repository):
    """Verifica se retorna lista vazia quando o arquivo não existe."""
    resultado = repository.carregarGarcons()

    assert resultado == []


def test_carregar_garcons_json_invalido(repository):
    """Verifica se retorna lista vazia quando o JSON é inválido."""
    repository.caminho_garcons_json.write_text(
        "{json inválido",
        encoding="utf-8"
    )

    resultado = repository.carregarGarcons()

    assert resultado == []
