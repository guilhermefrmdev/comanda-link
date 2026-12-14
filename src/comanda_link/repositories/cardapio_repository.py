from pathlib import Path
from ..domain.cardapio.item import Item
from ..enums.tipos_item import TiposItem
import json

class CardapioRepository:
    caminho_cardapio_json = Path(__file__).resolve().parent.parent / "database" / "cardapio.json"

    def salvarCardapio(self, itens) -> None:
        """Salva o cardapio no cardapio.json"""
        dados = [{"id": item.id, "nome": item.nome, "preco": item.preco,
                  "descricao": item.descricao, "tipo": item.tipo.name} for item in itens]

        with open(self.caminho_cardapio_json, "w", encoding="utf-8") as cardapio:
            json.dump(dados, cardapio, indent=2, ensure_ascii=False)

    def carregarCardapio(self) -> list[Item]:
        """Carrega o cardapio"""
        try:
            with open(self.caminho_cardapio_json, "r", encoding="utf-8") as cardapio:
                dados = json.load(cardapio)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

        return [Item(nome=d["nome"], preco=float(d["preco"]), descricao=d["descricao"],
                     tipo=TiposItem[d["tipo"]], id=d["id"]) for d in dados]
