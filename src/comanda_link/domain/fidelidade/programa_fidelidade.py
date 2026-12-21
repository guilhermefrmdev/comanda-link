"""Regras configuráveis e cálculos do programa de fidelidade."""

from decimal import ROUND_DOWN, Decimal


class ProgramaFidelidade:
    """Mantém as regras de acúmulo e resgate de pontos do restaurante."""

    def __init__(
        self,
        id: int,
        nome: str,
        pontos_por_real: Decimal,
        valor_por_ponto: Decimal,
        minimo_pontos_resgate: int,
        validade_pontos_dias: int,
        limite_percentual_cashback: Decimal,
        ativo: bool = True,
    ) -> None:
        """Cria um programa com regras fornecidas pelo chamador.

        Args:
            id: Identificador do programa.
            nome: Nome do programa.
            pontos_por_real: Quantidade de pontos gerados por real elegível.
            valor_por_ponto: Valor monetário de cada ponto resgatado.
            minimo_pontos_resgate: Quantidade mínima para resgatar.
            validade_pontos_dias: Validade dos novos lotes em dias.
            limite_percentual_cashback: Percentual máximo de desconto.
            ativo: Indica se créditos e resgates estão habilitados.

        Raises:
            ValueError: Se as configurações ou o estado inicial forem inválidos.
        """
        if type(id) is not int or id <= 0:
            raise ValueError("O identificador deve ser um inteiro positivo.")
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome do programa não pode ser vazio.")
        if type(ativo) is not bool:
            raise ValueError("O estado ativo deve ser booleano.")

        self._id: int = id
        self._nome: str = nome.strip()
        self._ativo: bool = ativo
        self.atualizar_configuracoes(
            pontos_por_real,
            valor_por_ponto,
            minimo_pontos_resgate,
            validade_pontos_dias,
            limite_percentual_cashback,
        )

    @property
    def id(self) -> int:
        """Retorna o identificador do programa."""
        return self._id

    @property
    def nome(self) -> str:
        """Retorna o nome do programa."""
        return self._nome

    @property
    def pontos_por_real(self) -> Decimal:
        """Retorna a taxa vigente de acúmulo."""
        return self._pontos_por_real

    @property
    def valor_por_ponto(self) -> Decimal:
        """Retorna o valor monetário vigente de cada ponto."""
        return self._valor_por_ponto

    @property
    def minimo_pontos_resgate(self) -> int:
        """Retorna a quantidade mínima de pontos para resgate."""
        return self._minimo_pontos_resgate

    @property
    def validade_pontos_dias(self) -> int:
        """Retorna a validade aplicada somente aos novos lotes."""
        return self._validade_pontos_dias

    @property
    def limite_percentual_cashback(self) -> Decimal:
        """Retorna o percentual máximo de cashback sobre o consumo elegível."""
        return self._limite_percentual_cashback

    @property
    def ativo(self) -> bool:
        """Indica se o programa aceita créditos e resgates."""
        return self._ativo

    def calcular_pontos(self, base: Decimal) -> int:
        """Calcula os pontos sobre o consumo elegível líquido do cashback.

        Args:
            base: Subtotal elegível após o desconto, excluindo taxas.

        Returns:
            Quantidade de pontos, descartando a parte fracionária.

        Raises:
            ValueError: Se a base não for um Decimal finito não negativo.
        """
        base = self._validar_base(base)
        return int(base * self._pontos_por_real)

    def validar_credito(self, base: Decimal) -> int:
        """Verifica se o crédito está habilitado e calcula os pontos da compra.

        Args:
            base: Subtotal elegível após o desconto, excluindo taxas.

        Returns:
            Quantidade de pontos autorizada para crédito, sem frações.

        Raises:
            ValueError: Se o programa estiver inativo ou a base for inválida.
        """
        if not self._ativo:
            raise ValueError("O programa está inativo.")
        return self.calcular_pontos(base)

    def calcular_cashback(self, pontos: int) -> Decimal:
        """Converte pontos em dinheiro, arredondando para centavos para baixo.

        Args:
            pontos: Quantidade inteira não negativa a converter.

        Returns:
            Valor monetário correspondente aos pontos.

        Raises:
            ValueError: Se a quantidade de pontos for inválida.
        """
        if type(pontos) is not int or pontos < 0:
            raise ValueError("Os pontos devem ser um inteiro não negativo.")
        return (pontos * self._valor_por_ponto).quantize(Decimal("0.01"), ROUND_DOWN)

    def calcular_limite(self, base: Decimal) -> Decimal:
        """Calcula o limite monetário de cashback da compra.

        Args:
            base: Subtotal elegível antes do desconto, excluindo taxas.

        Returns:
            Limite de cashback arredondado para centavos para baixo.

        Raises:
            ValueError: Se a base não for um Decimal finito não negativo.
        """
        base = self._validar_base(base)
        return (base * self._limite_percentual_cashback / 100).quantize(
            Decimal("0.01"), ROUND_DOWN
        )

    def validar_resgate(self, pontos: int, saldo: int, base: Decimal) -> Decimal:
        """Verifica se o resgate atende às regras vigentes.

        Args:
            pontos: Quantidade de pontos solicitada.
            saldo: Saldo válido disponível na conta.
            base: Subtotal elegível antes do desconto, excluindo taxas.

        Returns:
            Cashback autorizado para o resgate.

        Raises:
            ValueError: Se o programa estiver inativo ou os valores não
                atenderem às regras de quantidade, saldo, mínimo e limite.
        """
        if not self._ativo:
            raise ValueError("O programa está inativo.")
        if type(saldo) is not int or saldo < 0:
            raise ValueError("O saldo deve ser um inteiro não negativo.")
        cashback = self.calcular_cashback(pontos)
        limite = self.calcular_limite(base)
        if pontos < self._minimo_pontos_resgate:
            raise ValueError("Quantidade abaixo do mínimo de resgate.")
        if pontos > saldo:
            raise ValueError("Saldo insuficiente para o resgate.")
        if cashback <= 0 or cashback > limite:
            raise ValueError("Cashback nulo ou acima do limite da compra.")
        return cashback

    def atualizar_configuracoes(
        self,
        pontos_por_real: Decimal,
        valor_por_ponto: Decimal,
        minimo_pontos_resgate: int,
        validade_pontos_dias: int,
        limite_percentual_cashback: Decimal,
    ) -> None:
        """Atualiza as regras somente após validar todos os valores.

        A validade se aplica aos novos lotes. O valor por ponto se aplica
        aos resgates futuros, inclusive de pontos já acumulados.

        Args:
            pontos_por_real: Nova taxa positiva de acúmulo.
            valor_por_ponto: Novo valor monetário positivo por ponto.
            minimo_pontos_resgate: Nova quantidade inteira positiva mínima.
            validade_pontos_dias: Nova validade inteira positiva em dias.
            limite_percentual_cashback: Novo percentual, maior que zero e até 100.

        Raises:
            ValueError: Se alguma regra for inválida, preservando as anteriores.
        """
        for valor in (pontos_por_real, valor_por_ponto, limite_percentual_cashback):
            if not isinstance(valor, Decimal) or not valor.is_finite() or valor <= 0:
                raise ValueError("As taxas devem ser Decimal finitos e positivos.")
        if limite_percentual_cashback > 100:
            raise ValueError("O limite percentual não pode ultrapassar 100.")
        for quantidade in (minimo_pontos_resgate, validade_pontos_dias):
            if type(quantidade) is not int or quantidade <= 0:
                raise ValueError("Mínimo e validade devem ser inteiros positivos.")

        self._pontos_por_real: Decimal = pontos_por_real
        self._valor_por_ponto: Decimal = valor_por_ponto
        self._minimo_pontos_resgate: int = minimo_pontos_resgate
        self._validade_pontos_dias: int = validade_pontos_dias
        self._limite_percentual_cashback: Decimal = limite_percentual_cashback

    def habilitar(self) -> None:
        """Habilita novos créditos e resgates."""
        self._ativo = True

    def desabilitar(self) -> None:
        """Desabilita novos créditos e resgates sem alterar as demais regras."""
        self._ativo = False

    def _validar_base(self, base: Decimal) -> Decimal:
        """Valida e normaliza o valor monetário utilizado nos cálculos.

        Args:
            base: Subtotal elegível a validar.

        Returns:
            Base validada, normalizando zero negativo para ``Decimal("0")``.

        Raises:
            ValueError: Se a base não for um Decimal finito não negativo.
        """
        if not isinstance(base, Decimal) or not base.is_finite() or base < 0:
            raise ValueError("A base deve ser um Decimal finito não negativo.")
        return Decimal("0") if base == 0 else base
