from ...enums.tipos_item import TiposItem
from ..estoque.ingrediente import Ingrediente

class Item:
    """Classe correspondente a um Item do cardápio.

    Attributes:
        id (int): Identificação única do Item.
        nome (str): Nome do Item.
        preco (float): Preço do Item.
        descricao (str): Descrição do Item.
        tipo (TiposItem): Tipo do item.
        ingredientes (list of Ingrediente): Lista dos ingredientes necessários para o item.

    Todo:
        * Adicionar na persistência
    """

    def __init__(self, nome: str, preco: float, descricao: str, tipo: TiposItem, ingredientes: list[Ingrediente], id: int = None):
        self._id = id
        self.nome = nome
        self.preco = preco
        self.descricao = descricao
        self.tipo = tipo
        self.ingredientes = ingredientes

    @property
    def nome(self):
        """str: O nome do Item.

        O nome do Item deve ser uma string.
        """
        return self._nome

    @nome.setter
    def nome(self, novo_nome: str):
        if not isinstance(novo_nome, str):
            raise TypeError("Nome deve ser uma string")
        elif novo_nome.strip() == "":
            raise ValueError("O nome não pode ser vazio")
        else:
            self._nome = novo_nome.strip()

    @property
    def preco(self):
        """float: O preço do Item.

        O preço do Item deve ser um float.
        """
        return self._preco

    @preco.setter
    def preco(self, novo_preco: float):
        if not isinstance(novo_preco, float):
            raise TypeError("Preço deve ser um float")
        elif novo_preco == 0:
            raise ValueError("O preço não pode ser zero")
        else:
            self._preco = novo_preco

    @property
    def descricao(self):
        """str: A descrição do Item.

        O descrição do Item deve ser uma string.
        """
        return self._descricao

    @descricao.setter
    def descricao(self, nova_descricao: str):
        if not isinstance(nova_descricao, str):
            raise TypeError("Descrição deve ser uma string")
        elif nova_descricao.strip() == "":
            raise ValueError("A descrição não pode ser vazia")
        else:
            self._descricao = nova_descricao.strip()
    
    @property
    def tipo(self):
        """TiposItem: O tipo do Item.

        O tipo do Item deve ser uma instância de TiposItem.
        """
        return self._tipo

    @tipo.setter
    def tipo(self, novo_tipo: TiposItem):
        if not isinstance(novo_tipo, TiposItem):
            raise TypeError("O tipo deve ser um TiposItem")
        else:
            self._tipo = novo_tipo

    @property
    def ingredientes(self):
        """list of Ingrediente: Os ingredientes do Item.

        Os ingredientes do Item deve ser uma lista de instâncias de Ingrediente.
        """
        return self._ingredientes

    @ingredientes.setter
    def ingredientes(self, novos_ingredientes: Ingrediente):
        if isinstance(novos_ingredientes, list):
            # Verificação se alista de ingredientes não é vazia
            if not novos_ingredientes:
                raise ValueError("O item deve possuir pelo menos um ingrediente.")
        
            # Verificação se cada item da lista é uma instância de Ingrediente.
            for ingrediente in novos_ingredientes:
                if not isinstance(ingrediente, Ingrediente):
                    raise ValueError("A lista deve conter instâncias de Ingrediente.")

            # Se todos forem, salva a lista de ingredientes.
            self._ingredientes = novos_ingredientes
        else:
            # Se não for uma lista, lança uma excessão.
            raise ValueError("Deve ser uma instância de lista.")

    @property
    def id(self):
        """int: O identificador único do Item.

        O identificador do Item deve ser um int. E será ReadOnly.
        """
        return self._id

    def __str__(self):
        return f"{self.id=} | {self.nome=} | {self.descricao=} | {self.preco=} | {self.tipo} | {[f"{ingrediente.nome}" for ingrediente in self.ingredientes]}"