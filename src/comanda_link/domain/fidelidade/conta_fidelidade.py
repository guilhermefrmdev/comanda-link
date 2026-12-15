"""Conta de fidelidade com pontos por lote e histórico de operações."""

from datetime import datetime, timedelta
from decimal import Decimal

from .lote_pontos import LotePontos
from .mov_fidelidade import MovimentacaoFidelidade
from ...enums.mov_fidelidade_enum import TipoMovFidelidade
from .programa_fidelidade import ProgramaFidelidade

class ContaFidelidade:
    """Coordena os lotes e as movimentações de pontos de um cliente.

    Créditos e resgates recebem dados de pagamentos já confirmados. O chamador
    valida o limite da compra no programa antes de efetivar o resgate.
    Unicidade por cliente e transações persistentes pertencem aos services.
    """

    def __init__(
        self,
        id: int,
        cliente_id: int,
        programa: ProgramaFidelidade,
        data_criacao: datetime,
    ) -> None:
        
        """Cria uma conta sem lotes e sem movimentações.

        Args:
            id: Identificador da conta.
            cliente_id: Identificador do cliente titular.
            programa: Programa cujas regras serão aplicadas à conta.
            data_criacao: Instante da adesão.

        Raises:
            ValueError: Se os identificadores, programa ou data forem inválidos.
        """

        for identificador in (id, cliente_id):
            if type(identificador) is not int or identificador <= 0:
                raise ValueError("Os identificadores devem ser inteiros positivos.")
            
        if not isinstance(programa, ProgramaFidelidade):
            raise ValueError("O programa deve ser uma instância de ProgramaFidelidade.")
        
        if not isinstance(data_criacao, datetime):
            raise ValueError("A data de criação deve ser um datetime.")

        self._id: int = id
        self._cliente_id: int = cliente_id
        self._programa: ProgramaFidelidade = programa
        self._data_criacao: datetime = data_criacao
        self._lotes: list[LotePontos] = []
        self._movimentacoes: list[MovimentacaoFidelidade] = []

    @property
    def id(self) -> int:
        """Retorna o identificador da conta."""
        return self._id

    @property
    def cliente_id(self) -> int:
        """Retorna o identificador do cliente titular."""
        return self._cliente_id

    @property
    def programa(self) -> ProgramaFidelidade:
        """Retorna o programa associado à conta."""
        return self._programa

    @property
    def data_criacao(self) -> datetime:
        """Retorna o instante da adesão."""
        return self._data_criacao

    def consultar_saldo(self, agora: datetime) -> int:
        """Consulta o saldo após processar os lotes vencidos.

        Args:
            agora: Instante da consulta, com padrão de fuso compatível com a conta.

        Returns:
            Soma dos pontos restantes nos lotes válidos.

        Raises:
            ValueError: Se o instante for inválido ou anterior ao histórico.
        """
        self._processar_expiracoes(agora)
        return sum(lote.restante for lote in self._lotes)

    def consultar_historico(self, agora: datetime) -> tuple[MovimentacaoFidelidade, ...]:
        """Consulta os movimentos, incluindo expirações pendentes.

        Args:
            agora: Instante da consulta, com padrão de fuso compatível com a conta.

        """
        self._processar_expiracoes(agora)
        return tuple(self._movimentacoes)

    def consultar_lotes(self, agora: datetime) -> tuple[LotePontos, ...]:
        """Consulta os lotes registrados após processar expirações pendentes.

        Args:
            agora: Instante da consulta, com padrão de fuso compatível com a conta.

        """
        self._processar_expiracoes(agora)
        return tuple(self._lotes)

    def creditar(self, pontos: int, pagamento_id: int, agora: datetime) -> LotePontos:
        """Cria um lote e registra o crédito de um pagamento confirmado.

        Args:
            pontos: Quantidade positiva previamente calculada pelo programa.
            pagamento_id: Identificador do pagamento confirmado.
            agora: Instante do crédito, com padrão de fuso compatível com a conta.

        Returns:
            Lote criado com a validade vigente do programa.

        Raises:
            ValueError: Se os dados forem inválidos, o programa estiver inativo,
                o instante for anterior ao histórico ou o crédito for duplicado.
        """
        self._validar_operacao(pontos, pagamento_id, TipoMovFidelidade.CREDITO)
        self._validar_instante(agora)
        lote = LotePontos(
            id=len(self._lotes) + 1,
            pontos=pontos,
            data_aquisicao=agora,
            data_expiracao=agora + timedelta(days=self._programa.validade_pontos_dias),
        )

        self._processar_expiracoes(agora)
        self._lotes.append(lote)
        self._movimentacoes.append(MovimentacaoFidelidade(
            id=len(self._movimentacoes) + 1,
            tipo=TipoMovFidelidade.CREDITO,
            quantidade_pontos=pontos,
            data=agora,
            pagamento_id=pagamento_id,
            valor_cashback=None,
            alocacoes=((lote.id, pontos),),
        ))
        return lote

    def resgatar(
        self, pontos: int, cashback: Decimal, pagamento_id: int, agora: datetime
    ) -> MovimentacaoFidelidade:
        """Consome os lotes por validade, aquisição e identificador (FEFO).

        O chamador deve validar o limite percentual com o subtotal elegível em
        ProgramaFidelidade.validar_resgate antes da confirmação do pagamento.
        O resgate deve preceder o crédito referente ao mesmo pagamento.

        Args:
            pontos: Quantidade positiva solicitada para resgate.
            cashback: Cashback autorizado pelas regras vigentes do programa.
            pagamento_id: Identificador do pagamento confirmado.
            agora: Instante do resgate, com padrão de fuso compatível com a conta.

        Returns:
            Movimento com os pontos consumidos de cada lote.

        Raises:
            ValueError: Se os dados, saldo, mínimo, estado do programa ou ordem
                das operações forem inválidos, ou se o resgate for duplicado.
                Expirações processadas na consulta de saldo ficam registradas.
        """
        self._validar_operacao(pontos, pagamento_id, TipoMovFidelidade.RESGATE)
        if pontos < self._programa.minimo_pontos_resgate:
            raise ValueError("Quantidade abaixo do mínimo de resgate.")
        
        if (
            not isinstance(cashback, Decimal)
            or not cashback.is_finite()
            or cashback <= 0
            or cashback != self._programa.calcular_cashback(pontos)
        ):
            raise ValueError("Cashback incompatível com os pontos solicitados.")
        
        if any(
            movimento.pagamento_id == pagamento_id
            and movimento.tipo is TipoMovFidelidade.CREDITO
            for movimento in self._movimentacoes
        ):
            raise ValueError("O resgate deve ocorrer antes do crédito do pagamento.")
        
        if pontos > self.consultar_saldo(agora):
            raise ValueError("Saldo insuficiente para o resgate.")

        restantes = pontos
        alocacoes: list[tuple[int, int]] = []

        for lote in self._ordenar_lotes_por_validade():
            quantidade = min(restantes, lote.restante)
            lote.consumir(quantidade, agora)
            alocacoes.append((lote.id, quantidade))
            restantes -= quantidade
            if restantes == 0:
                break

        movimento = MovimentacaoFidelidade(
            id=len(self._movimentacoes) + 1,
            tipo=TipoMovFidelidade.RESGATE,
            quantidade_pontos=pontos,
            data=agora,
            pagamento_id=pagamento_id,
            valor_cashback=cashback,
            alocacoes=tuple(alocacoes),
        )
        self._movimentacoes.append(movimento)
        return movimento

    def _processar_expiracoes(self, agora: datetime) -> None:
        """Expira os pontos vencidos e registra cada perda uma única vez.

        Args:
            agora: Instante de referência.
        """
        self._validar_instante(agora)
        for lote in self._lotes:
            pontos = lote.expirar(agora)
            if pontos:
                self._movimentacoes.append(MovimentacaoFidelidade(
                    id=len(self._movimentacoes) + 1,
                    tipo=TipoMovFidelidade.EXPIRACAO,
                    quantidade_pontos=pontos,
                    data=agora,
                    pagamento_id=None,
                    valor_cashback=None,
                    alocacoes=((lote.id, pontos),),
                ))

    def _ordenar_lotes_por_validade(self) -> list[LotePontos]:
        """Obtém os lotes com pontos restantes em ordem FEFO.

        Returns:
            Lotes ordenados por expiração, aquisição e identificador.
        """
        return sorted(
            (lote for lote in self._lotes if lote.restante > 0),
            key=lambda lote: (lote.expiracao, lote.aquisicao, lote.id),
        )

    def _validar_instante(self, agora: datetime) -> None:
        """Impede operações anteriores à criação ou ao último movimento.

        Args:
            agora: Instante de referência.

        Raises:
            ValueError: Se o instante for inválido, incompatível com o padrão de
                fuso da conta ou anterior à criação ou ao último movimento.
        """
        if not isinstance(agora, datetime):
            raise ValueError("O instante deve ser um datetime.")
        if (agora.utcoffset() is None) != (self._data_criacao.utcoffset() is None):
            raise ValueError("Os instantes devem usar um padrão de fuso compatível.")
        ultima_data = (
            self._movimentacoes[-1].data if self._movimentacoes else self._data_criacao
        )
        if agora < ultima_data:
            raise ValueError("O instante não pode ser anterior ao histórico da conta.")

    def _validar_operacao(
        self, pontos: int, pagamento_id: int, tipo: TipoMovFidelidade
    ) -> None:
        """Valida quantidade, pagamento, programa e duplicidade na conta.

        Args:
            pontos: Quantidade de pontos movimentada.
            pagamento_id: Identificador do pagamento confirmado.
            tipo: Tipo de operação solicitada.

        Raises:
            ValueError: Se os valores forem inválidos, o programa estiver
                inativo ou a operação já tiver sido registrada para o pagamento.
        """
        if not self._programa.ativo:
            raise ValueError("O programa está inativo.")
        
        if type(pontos) is not int or pontos <= 0:
            raise ValueError("Os pontos devem ser um inteiro positivo.")
        
        if type(pagamento_id) is not int or pagamento_id <= 0:
            raise ValueError("O identificador do pagamento deve ser um inteiro positivo.")
        
        if any(
            movimento.pagamento_id == pagamento_id and movimento.tipo is tipo
            for movimento in self._movimentacoes
        ):
            raise ValueError("Esta operação já foi registrada para o pagamento.")
