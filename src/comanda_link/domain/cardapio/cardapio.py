from .item import Item
from ...repositories.cardapio_repository import CardapioRepository

class Cardapio(CardapioRepository):
    """Classe que remete ao cardápio do estabelecimento.

    Attributes:
        lista_de_itens (list of Item): lista dos itens que tem no cardápio.
    """    

    def __init__(self):
        self.__lista_de_itens = self.carregarCardapio()

    @property
    def lista_de_itens(self):
        """list of Item: Lista dos itens do cardapio"""

        return list(self.__lista_de_itens)

    # Limpar Cardapio
    def limparCardapio(self) -> None:
        """Remove todos os itens do cardápio, na memória e no arquivo."""
        self.__lista_de_itens.clear()
        self.salvarCardapio(self.__lista_de_itens)

    # Adicionar Item
    def adicionarItem(self, item: Item) -> None:
        """Adiciona um item ao cardápio.

        Args:
            item (Item): Item que vai ser adicionado ao cardápio.
        """

        if not isinstance(item, Item):
            raise TypeError("O item deve ser uma instância de Item.")
        else:
            if item.id is None:
                item._id = max((existente.id for existente in self.__lista_de_itens), default=0) + 1
            elif any(existente.id == item.id for existente in self.__lista_de_itens):
                raise ValueError("Já existe um item com esse ID.")
            self.__lista_de_itens.append(item)
            self.salvarCardapio(self.__lista_de_itens)

    # Deletar Item
    def deletarItem(self, item_id: int) -> None:
        """Deleta um item do cardapio pelo seu ID.

        Args:
            item_id (int): Id do item a ser deletado.
        """
        if not isinstance(item_id, int):
            raise TypeError("O id do item deve ser um int.")
        else:
            item = next((item for item in self.__lista_de_itens if item.id == item_id), None)

            if item is None:
                raise ValueError("Item não encontrado")

            self.__lista_de_itens.remove(item)
            self.salvarCardapio(self.__lista_de_itens)

    # Atualizar Item
    def atualizarItem(self, item_id: int, novo_item: Item) -> None:
        """Atualiza um item existente do cardápio.
        
        Args:
            item_id (int): Id do item a ser alterado.
            novo_item (Item): Item alterado.
        """

        if not isinstance(item_id, int):
            raise TypeError("O id do item deve ser um int.")

        if not isinstance(novo_item, Item):
            raise TypeError("O novo item deve ser uma instância de Item.")

        item_atual = next((item for item in self.__lista_de_itens if item.id == item_id), None)

        if item_atual is None:
            raise ValueError("Item não encontrado.")

        item_atual.nome = novo_item.nome
        item_atual.preco = novo_item.preco
        item_atual.descricao = novo_item.descricao
        item_atual.tipo = novo_item.tipo
        item_atual.ingredientes = novo_item.ingredientes

        self.salvarCardapio(self.__lista_de_itens)
