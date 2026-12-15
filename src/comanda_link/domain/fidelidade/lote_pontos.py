"""Pontos adquiridos juntos e sujeitos à mesma validade."""

from datetime import datetime


class LotePontos:
    """Mantém a quantidade disponível e a validade de um lote."""

    def __init__(
        self,
        id: int,
        pontos: int,
        data_aquisicao: datetime,
        data_expiracao: datetime,
    ) -> None:
        """Cria um lote com todos os pontos disponíveis.

        Args:
            id: Identificador do lote dentro da conta.
            pontos: Quantidade inteira e positiva adquirida.
            data_aquisicao: Instante da aquisição.
            data_expiracao: Instante a partir do qual o lote vence.

        Raises:
            ValueError: Se o identificador, a quantidade ou o intervalo de validade for inválido.
        """
        if type(id) is not int or id <= 0:
            raise ValueError("O identificador do lote deve ser um inteiro positivo.")
        
        if type(id) is not int or id <= 0:
            raise ValueError("O identificador do lote deve ser um inteiro positivo.")
        if type(pontos) is not int or pontos <= 0:
            raise ValueError("Os pontos devem ser um inteiro positivo.")
        
        if not isinstance(data_aquisicao, datetime) or not isinstance(data_expiracao, datetime):
            raise ValueError("As datas de aquisição e expiração devem ser datetime.")
        
        if (data_aquisicao.utcoffset() is None) != (data_expiracao.utcoffset() is None):
            raise ValueError("Os instantes devem usar um padrão de fuso compatível.")
        
        if not isinstance(data_aquisicao, datetime) or not isinstance(data_expiracao, datetime):
            raise ValueError("As datas de aquisição e expiração devem ser datetime.")
        if (data_aquisicao.utcoffset() is None) != (data_expiracao.utcoffset() is None):
            raise ValueError("Os instantes devem usar um padrão de fuso compatível.")
        if data_expiracao <= data_aquisicao:
            raise ValueError("A expiração deve ser posterior à aquisição.")
        
        self._id: int = id
        self._pontos_originais: int = pontos
        self._pontos_restantes: int = pontos
        self._data_aquisicao: datetime = data_aquisicao
        self._data_expiracao: datetime = data_expiracao

    @property
    def id(self) -> int:
        """Retorna o identificador do lote."""
        return self._id

    @property
    def pontos_originais(self) -> int:
        """Retorna a quantidade original de pontos do lote."""
        return self._pontos_originais

    @property
    def restante(self) -> int:
        """Retorna a quantidade ainda não consumida ou expirada."""
        return self._pontos_restantes

    @property
    def aquisicao(self) -> datetime:
        """Retorna o instante de aquisição."""
        return self._data_aquisicao

    @property
    def expiracao(self) -> datetime:
        """Retorna o instante de expiração."""
        return self._data_expiracao

    def verificar_expiracao(self, agora: datetime) -> bool:
        """Verifica a validade do lote.

        Args:
            agora: Instante de referência, com o mesmo padrão de fuso do lote.

        Returns:
            True quando o instante de expiração foi alcançado.

        Raises:
            ValueError: Se o instante for inválido ou incompatível com o fuso do lote.
        """
        self._validar_instante(agora)
        return agora >= self._data_expiracao

    def consumir(self, qtd: int, agora: datetime) -> None:
        """Consome pontos de um lote válido.

        Args:
            qtd: Quantidade inteira e positiva a consumir.
            agora: Instante da operação.

        Raises:
            ValueError: Se a quantidade, o saldo ou a validade for inválido.
        """
        self._validar_instante(agora)
        if type(qtd) is not int or not 0 < qtd <= self._pontos_restantes:
            raise ValueError("Quantidade inválida ou saldo do lote insuficiente.")
        if agora < self._data_aquisicao or self.verificar_expiracao(agora):
            raise ValueError("O lote não está válido neste instante.")
        self._pontos_restantes -= qtd

    def expirar(self, agora: datetime) -> int:
        """Zera os pontos de um lote vencido.

        Args:
            agora: Instante de referência.

        Returns:
            Quantidade expirada, ou zero se não houver pontos a expirar.
        """
        if not self.verificar_expiracao(agora):
            return 0
        pontos = self._pontos_restantes
        self._pontos_restantes = 0
        return pontos

    def _validar_instante(self, agora: datetime) -> None:
        """Valida se o instante é um datetime com padrão de fuso compatível."""
        if not isinstance(agora, datetime):
            raise ValueError("O instante deve ser um datetime.")
        if (agora.utcoffset() is None) != (self._data_aquisicao.utcoffset() is None):
            raise ValueError("Os instantes devem usar um padrão de fuso compatível.")