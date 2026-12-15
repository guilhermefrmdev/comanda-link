from pathlib import Path

# Criar o arquivo database.db quando importar os repositórios
raiz = Path(__file__).resolve().parent.parent
caminho_db = raiz / "database" / "database.db"
caminho_json_cardapio = raiz / "database" / "cardapio.json"

with open(caminho_db, "w") as db:
    pass

if not caminho_json_cardapio.is_file():
    with open(caminho_json_cardapio, "w") as json:
        pass