from pathlib import Path
from ..domain.cardapio.item import Item
from ..enums.tipos_item import TiposItem
from ..domain.estoque.ingrediente import Ingrediente
import json

class CardapioRepository:
    caminho_cardapio_json = Path(__file__).resolve().parent.parent / "database" / "cardapio.json"

    def salvarCardapio(self, itens: list[Item]) -> None:
        """Salva o cardapio no cardapio.json"""
        dados = [{
                    "id": item.id,
                    "nome": item.nome,
                    "preco": item.preco,
                    "descricao": item.descricao,
                    "tipo": item.tipo.name,
                    "ingredientes": [
                        {
                            "id": ingrediente.id,
                            "nome": ingrediente.nome,
                            "valor_unit": ingrediente.valor_unit,
                            "quantidade": ingrediente.quantidade
                        } for ingrediente in item.ingredientes
                    ]
                  } for item in itens]

        with open(self.caminho_cardapio_json, "w", encoding="utf-8") as cardapio:
            json.dump(dados, cardapio, indent=2, ensure_ascii=False)

    def carregarCardapio(self) -> list[Item]:
        """Carrega o cardápio."""
        try:
            with open(self.caminho_cardapio_json, "r", encoding="utf-8") as cardapio:
                dados = json.load(cardapio)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

        return [
            Item(
                nome=d["nome"],
                preco=float(d["preco"]),
                descricao=d["descricao"],
                tipo=TiposItem[d["tipo"]],
                ingredientes=[
                    Ingrediente(
                        id=ingrediente["id"],
                        nome=ingrediente["nome"],
                        valor_unit=float(ingrediente["valor_unit"]),
                        quantidade=int(ingrediente["quantidade"])
                    )
                    for ingrediente in d["ingredientes"]
                ],
                id=d["id"]
            )
            for d in dados
        ]
