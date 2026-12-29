from .ingrediente import Ingrediente


class EstoqueError(Exception):
    """Exceção para quando a operação não for permitida no estado atual do estoque."""


class Estoque:
    def __init__(self, capacidade: int):
        #VERIFICA SE A CAPACIDADE É MAIOR QUE 0 ANTES DE CRIAR O ESTOQUE.
        if capacidade <= 0:
            raise ValueError("A capacidade deve ser maior que zero!")
        self.capacidade = capacidade
        self._ingredientes: dict[str, Ingrediente] = {}

    #SOMA A QUANTIDADE TOTAL DE TODOS OS INGREDIENTES DO ESTOQUE.
    @property
    def quantidade_total(self) -> int:
        return sum(i.quantidade for i in self._ingredientes.values())

    #ADICIONA UM INGREDIENTE NO ESTOQUE, MAS ANTE DISSO VALIDA SE A QUANTIDADE É MAIOR QUE 0 OU SE A QUANTIDADE IRÁ EXCEDER O LIMITE DA CAPACIDADE DO ESTOQUE.
    def adicionar_ingrediente(self, ingrediente: Ingrediente):
        if not ingrediente.nome or not ingrediente.nome.strip():
            raise ValueError("O nome do ingrediente não pode ser vazio!")
        if ingrediente.valor_unit < 0:
            raise ValueError("O valor unitário não pode ser negativo!")
        if ingrediente.quantidade <= 0:
            raise ValueError("A quantidade deve ser maior que zero!")
        if self.quantidade_total + ingrediente.quantidade > self.capacidade:
            raise EstoqueError("Capacidade do estoque excedida!")

        chave = self._chave(ingrediente.nome)
        if chave in self._ingredientes:
            self._ingredientes[chave].quantidade += ingrediente.quantidade
        else:
            self._ingredientes[chave] = Ingrediente(
                ingrediente.id,
                ingrediente.nome.strip(),
                ingrediente.valor_unit,
                ingrediente.quantidade,
            )

    #REMOVE UM INGREDIENTE DO ESTOQUE, MAS ANTES DISSO VALIDA DE A QUANTIDADE É MAIOR QUE 0, NÃO DEIXA REMOVER UM INGREDIENTE QUE NÃO ESTÁ NO ESTOQUE E NÃO DEIXA REMOVER MAIS DO QUE A QUANTIDADE QUE TEM NO ESTOQUE.
    def remover_ingrediente(self, nome: str, quantidade: int):
        if quantidade <= 0:
            raise ValueError("A quantidade deve ser maior que zero")

        chave = self._chave(nome)
        existente = self._ingredientes.get(chave)
        if existente is None:
            raise EstoqueError(f"Ingrediente '{nome}' não encontrado")
        if quantidade > existente.quantidade:
            raise EstoqueError(f"Estoque insuficiente de '{nome}'")

        existente.quantidade -= quantidade
        if existente.quantidade == 0:
            del self._ingredientes[chave]

    #DEVOLVE 0 PARA INGREDIENTE QUE NÃO EXISTE.
    def verificar_quantidade(self, nome: str) -> int:
        existente = self._ingredientes.get(self._chave(nome))
        return existente.quantidade if existente else 0

    #LISTA TODOS OS INGREDIENTES DO ESTOQUE.
    def listar_ingredientes(self) -> list[Ingrediente]:
        return [
            Ingrediente(i.id, i.nome, i.valor_unit, i.quantidade)
            for i in self._ingredientes.values()
        ]

    @staticmethod
    def _chave(nome: str) -> str:
        return nome.strip().lower()