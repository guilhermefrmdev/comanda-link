from collections.abc import Iterator
from pathlib import Path
import sqlite3
from unittest.mock import Mock, patch

import pytest

from comanda_link.domain.comanda.comanda import Comanda
from comanda_link.domain.comanda.status_comanda_enum import StatusComanda
from comanda_link.domain.funcionario.garcom import Garcom
from comanda_link.domain.mesa.mesa import Mesa
from comanda_link.domain.mesa.statusMesaEnum import StatusMesa
from comanda_link.domain.observer.observador import Observador
from comanda_link.domain.pedido.itemPedido import ItemPedido
from comanda_link.domain.pedido.pedido import Pedido
from comanda_link.domain.pedido.pedidoDelivery import PedidoDelivery
from comanda_link.domain.pedido.statusPedidoEnum import StatusPedido
from comanda_link.repositories.comanda_repository import ComandaRepository


@pytest.fixture
def repo() -> Iterator[ComandaRepository]:
    """Disponibiliza um banco isolado e fecha a conexão ao final.

    Yields:
        Repositório SQLite em memória.
    """
    repositorio = ComandaRepository(":memory:")
    try:
        yield repositorio
    finally:
        repositorio.conexao.close()


@pytest.fixture
def comanda() -> Comanda:
    """Cria uma comanda com um pedido e dois itens.

    Returns:
        Comanda com listas explícitas para evitar os padrões mutáveis do domínio.
    """
    pedido = Pedido(10, StatusPedido.EM_PREPARO)
    pedido.adicionar_item(ItemPedido("Suco de caju", 2, 5.5))
    pedido.adicionar_item(ItemPedido("Pão de queijo", 1, 4.0))
    return Comanda(
        mesa=Mesa(7, StatusMesa.EM_USO),
        garcom=Garcom(3, "João"),
        status=StatusComanda.ABERTA,
        lista_de_pedidos=[pedido],
        observadores=[],
    )


def test_repositorio_inicia_vazio(repo: ComandaRepository) -> None:
    """Verifica listagem, consulta e remoção em um banco recém-criado."""
    assert repo.listar() == []
    assert repo.buscar_por_id(999) is None
    assert repo.remover(999) is False


def test_salvar_e_buscar_preserva_associacoes_e_itens(
    repo: ComandaRepository, comanda: Comanda
) -> None:
    """Verifica a reconstrução completa dos dados salvos."""
    assert repo.salvar(comanda, 42) is None
    recuperada = repo.buscar_por_id(42)
    assert isinstance(recuperada, Comanda)
    assert recuperada is not comanda
    assert recuperada.status is StatusComanda.ABERTA
    assert recuperada.mesa.numero == 7
    assert recuperada.mesa.status is StatusMesa.EM_USO
    assert recuperada.garcom.id == 3
    assert recuperada.garcom.nome == "João"
    assert len(recuperada.lista_de_pedidos) == 1
    pedido = recuperada.lista_de_pedidos[0]
    assert type(pedido) is Pedido
    assert pedido.id_pedido == 10
    assert pedido.status is StatusPedido.EM_PREPARO
    assert [(i.produto, i.quantidade, i.preco_unitario) for i in pedido.itens] == [
        ("Suco de caju", 2, 5.5), ("Pão de queijo", 1, 4.0)
    ]
    assert pedido.total() == pytest.approx(15.0)


@pytest.mark.parametrize("status", list(StatusComanda))
def test_preserva_cada_status_da_comanda(
    repo: ComandaRepository, comanda: Comanda, status: StatusComanda
) -> None:
    """Verifica a conversão de todos os estados entre enum e banco."""
    comanda.status = status
    repo.salvar(comanda, 1)
    recuperada = repo.buscar_por_id(1)
    assert recuperada is not None
    assert recuperada.status is status


@pytest.mark.parametrize("status", list(StatusPedido))
def test_preserva_delivery_e_status_do_pedido(
    repo: ComandaRepository, comanda: Comanda, status: StatusPedido
) -> None:
    """Verifica subtipo, entrega, itens, ordem e estado dos pedidos."""
    delivery = PedidoDelivery(20, "Rua São José, 15", 6.5, status)
    delivery.adicionar_item(ItemPedido("Pizza", 2, 30.0))
    comanda.lista_de_pedidos.append(delivery)
    repo.salvar(comanda, 1)
    recuperada = repo.buscar_por_id(1)
    assert recuperada is not None
    assert [p.id_pedido for p in recuperada.lista_de_pedidos] == [10, 20]
    pedido = recuperada.lista_de_pedidos[1]
    assert isinstance(pedido, PedidoDelivery)
    assert pedido.endereco == "Rua São José, 15"
    assert pedido.taxa_entrega == pytest.approx(6.5)
    assert pedido.status is status
    assert pedido.itens[0].produto == "Pizza"
    assert pedido.itens[0].quantidade == 2
    assert pedido.itens[0].preco_unitario == pytest.approx(30.0)
    assert pedido.total() == pytest.approx(66.5)


def test_atualizar_substitui_dados_sem_duplicar_registro(
    repo: ComandaRepository, comanda: Comanda
) -> None:
    """Verifica atualização de todas as associações no mesmo identificador."""
    repo.salvar(comanda, 1)
    comanda.status = StatusComanda.FECHADA
    comanda.mesa = Mesa(9, StatusMesa.RESERVADA)
    comanda.garcom = Garcom(8, "Maria")
    comanda.lista_de_pedidos = [Pedido(30, StatusPedido.ENTREGUE)]
    repo.salvar(comanda, 1)
    assert len(repo.listar()) == 1
    recuperada = repo.buscar_por_id(1)
    assert recuperada is not None
    assert recuperada.status is StatusComanda.FECHADA
    assert recuperada.mesa.numero == 9
    assert recuperada.mesa.status is StatusMesa.RESERVADA
    assert recuperada.garcom.id == 8
    assert recuperada.garcom.nome == "Maria"
    assert [p.id_pedido for p in recuperada.lista_de_pedidos] == [30]
    assert recuperada.lista_de_pedidos[0].status is StatusPedido.ENTREGUE
    assert recuperada.lista_de_pedidos[0].itens == []


def test_atualizar_permite_esvaziar_pedidos(
    repo: ComandaRepository, comanda: Comanda
) -> None:
    """Verifica que pedidos anteriores não permanecem após salvar lista vazia."""
    repo.salvar(comanda, 1)
    comanda.lista_de_pedidos.clear()
    repo.salvar(comanda, 1)
    recuperada = repo.buscar_por_id(1)
    assert recuperada is not None
    assert recuperada.lista_de_pedidos == []


def test_listar_ordena_por_id_e_preserva_comandas_da_mesma_mesa(
    repo: ComandaRepository, comanda: Comanda
) -> None:
    """Verifica que a identidade persistida independe do número da mesa."""
    comanda.garcom = Garcom(30, "Terceiro")
    repo.salvar(comanda, 30)
    comanda.garcom = Garcom(10, "Primeiro")
    repo.salvar(comanda, 10)
    comanda.garcom = Garcom(20, "Segundo")
    repo.salvar(comanda, 20)
    comandas = repo.listar()
    assert [c.garcom.nome for c in comandas] == ["Primeiro", "Segundo", "Terceiro"]
    assert [c.mesa.numero for c in comandas] == [7, 7, 7]


def test_remover_afeta_somente_o_identificador_informado(
    repo: ComandaRepository, comanda: Comanda
) -> None:
    """Verifica remoção, repetição e preservação dos demais registros."""
    repo.salvar(comanda, 1)
    repo.salvar(comanda, 2)
    assert repo.remover(1) is True
    assert repo.buscar_por_id(1) is None
    assert repo.remover(1) is False
    assert repo.buscar_por_id(2) is not None
    assert len(repo.listar()) == 1


@pytest.mark.parametrize("id_invalido", [0, -1, True, False, 1.5, "1", None])
def test_rejeita_identificadores_invalidos_sem_gravar(
    repo: ComandaRepository, comanda: Comanda, id_invalido: object
) -> None:
    """Verifica rejeição de IDs que não sejam inteiros positivos."""
    with pytest.raises(ValueError, match="inteiro positivo"):
        repo.salvar(comanda, id_invalido)  # type: ignore[arg-type]
    assert repo.listar() == []


@pytest.mark.parametrize("objeto", [None, "comanda", object()])
def test_rejeita_objeto_que_nao_e_comanda(
    repo: ComandaRepository, objeto: object
) -> None:
    """Verifica validação do objeto recebido antes da gravação."""
    with pytest.raises(TypeError, match="Tipo de comanda inválido"):
        repo.salvar(objeto, 1)  # type: ignore[arg-type]
    assert repo.listar() == []


def test_pedido_invalido_nao_sobrescreve_registro(
    repo: ComandaRepository, comanda: Comanda
) -> None:
    """Verifica preservação dos dados anteriores quando um pedido é inválido."""
    repo.salvar(comanda, 1)
    comanda.lista_de_pedidos.append(object()) #type: ignore
    with pytest.raises(TypeError, match="Tipo de pedido inválido"):
        repo.salvar(comanda, 1)
    recuperada = repo.buscar_por_id(1)
    assert recuperada is not None
    assert [p.id_pedido for p in recuperada.lista_de_pedidos] == [10]


def test_falha_de_serializacao_preserva_registro(
    repo: ComandaRepository, comanda: Comanda
) -> None:
    """Verifica que um produto não serializável não apaga o estado salvo."""
    repo.salvar(comanda, 1)
    comanda.lista_de_pedidos[0].itens[0].produto = object()
    with pytest.raises(TypeError):
        repo.salvar(comanda, 1)
    recuperada = repo.buscar_por_id(1)
    assert recuperada is not None
    assert recuperada.lista_de_pedidos[0].itens[0].produto == "Suco de caju"


def test_falha_sql_preserva_estado_e_permite_novo_salvamento(
    repo: ComandaRepository, comanda: Comanda
) -> None:
    """Verifica rollback e reutilização da conexão após violação de restrição."""
    repo.salvar(comanda, 1)
    comanda.garcom.nome = None #type: ignore
    comanda.status = StatusComanda.PAGA
    with pytest.raises(sqlite3.IntegrityError):
        repo.salvar(comanda, 1)
    recuperada = repo.buscar_por_id(1)
    assert recuperada is not None
    assert recuperada.status is StatusComanda.ABERTA
    assert recuperada.garcom.nome == "João"
    comanda.garcom.nome = "Maria"
    repo.salvar(comanda, 1)
    recuperada = repo.buscar_por_id(1)
    assert recuperada is not None
    assert recuperada.status is StatusComanda.PAGA


def test_persistencia_nao_muta_comanda_nem_dispara_eventos(
    repo: ComandaRepository, comanda: Comanda
) -> None:
    """Verifica isolamento dos observadores e ausência de atributos adicionados."""
    observador = Mock(spec=Observador)
    comanda.observadores.append(observador)
    atributos = vars(comanda).copy()
    with patch.object(Comanda, "notificar") as notificar:
        repo.salvar(comanda, 1)
        recuperada = repo.buscar_por_id(1)
        listadas = repo.listar()
        repo.remover(1)
    notificar.assert_not_called()
    observador.atualizar.assert_not_called()
    assert vars(comanda) == atributos
    assert comanda.observadores == [observador]
    assert recuperada is not None
    assert recuperada.observadores == []
    assert listadas[0].observadores == []
    assert recuperada.observadores is not listadas[0].observadores


def test_alteracoes_em_memoria_exigem_novo_salvamento(
    repo: ComandaRepository, comanda: Comanda
) -> None:
    """Verifica independência entre cópias recuperadas e o registro persistido."""
    repo.salvar(comanda, 1)
    comanda.mesa.numero = 99
    comanda.lista_de_pedidos.clear()
    recuperada = repo.buscar_por_id(1)
    assert recuperada is not None
    assert recuperada.mesa.numero == 7
    assert len(recuperada.lista_de_pedidos) == 1
    recuperada.garcom.nome = "Alterado"
    recuperada.lista_de_pedidos[0].itens.clear()
    novamente = repo.buscar_por_id(1)
    assert novamente is not None
    assert novamente.garcom.nome == "João"
    assert len(novamente.lista_de_pedidos[0].itens) == 2


def test_fluxo_persistido_apos_reabrir_banco(
    tmp_path: Path, comanda: Comanda
) -> None:
    """Verifica criação do diretório, salvamento, atualização e remoção duráveis."""
    caminho = tmp_path / "dados" / "comandas.db"
    primeiro = ComandaRepository(caminho)
    try:
        primeiro.salvar(comanda, 1)
    finally:
        primeiro.conexao.close()
    segundo = ComandaRepository(str(caminho))
    try:
        recuperada = segundo.buscar_por_id(1)
        assert recuperada is not None
        assert recuperada.lista_de_pedidos[0].total() == pytest.approx(15.0)
        recuperada.status = StatusComanda.PAGA
        segundo.salvar(recuperada, 1)
    finally:
        segundo.conexao.close()
    terceiro = ComandaRepository(caminho)
    try:
        recuperada = terceiro.buscar_por_id(1)
        assert recuperada is not None
        assert recuperada.status is StatusComanda.PAGA
        assert terceiro.remover(1) is True
    finally:
        terceiro.conexao.close()
    quarto = ComandaRepository(caminho)
    try:
        assert quarto.listar() == []
    finally:
        quarto.conexao.close()
