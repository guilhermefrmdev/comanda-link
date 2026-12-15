"""Testes unitários do ClienteRepository."""

import json
import pytest

from comanda_link.domain.cliente.cliente import Cliente
from comanda_link.repositories.cliente_repository import ClienteRepository


@pytest.fixture
def repository(tmp_path):
    """Cria um repositório com arquivo temporário."""
    repo = ClienteRepository()
    repo.caminho_clientes_json = tmp_path / "clientes.json"
    return repo


@pytest.fixture
def clientes():
    """Cria uma lista de clientes para os testes."""
    return [
        Cliente(1, "Carlos", "Rua A", "88999990000"),
        Cliente(2, "João", "Rua B", "88988880000")
    ]


def test_salvar_clientes(repository, clientes):
    """Verifica se os clientes são salvos no arquivo JSON."""
    repository.salvarClientes(clientes)

    assert repository.caminho_clientes_json.exists()

    with open(repository.caminho_clientes_json, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    assert len(dados) == 2
    assert dados[0]["nome"] == "Carlos"
    assert dados[1]["nome"] == "João"


def test_carregar_clientes(repository, clientes):
    """Verifica se os clientes são carregados corretamente."""
    repository.salvarClientes(clientes)

    resultado = repository.carregarClientes()

    assert len(resultado) == 2
    assert isinstance(resultado[0], Cliente)
    assert resultado[0].id == 1
    assert resultado[0].nome == "Carlos"
    assert resultado[0].endereco == "Rua A"
    assert resultado[0].telefone == "88999990000"

    assert resultado[1].id == 2
    assert resultado[1].nome == "João"
    assert resultado[1].endereco == "Rua B"
    assert resultado[1].telefone == "88988880000"


def test_salvar_e_carregar_clientes(repository, clientes):
    """Verifica a persistência dos dados dos clientes."""
    repository.salvarClientes(clientes)

    resultado = repository.carregarClientes()

    assert len(resultado) == len(clientes)

    for original, carregado in zip(clientes, resultado):
        assert carregado.id == original.id
        assert carregado.nome == original.nome
        assert carregado.endereco == original.endereco
        assert carregado.telefone == original.telefone


def test_carregar_clientes_arquivo_inexistente(repository):
    """Verifica se retorna lista vazia quando o arquivo não existe."""
    resultado = repository.carregarClientes()

    assert resultado == []


def test_carregar_clientes_json_invalido(repository):
    """Verifica se retorna lista vazia quando o JSON é inválido."""
    repository.caminho_clientes_json.write_text(
        "{json inválido",
        encoding="utf-8"
    )

    resultado = repository.carregarClientes()

    assert resultado == []
