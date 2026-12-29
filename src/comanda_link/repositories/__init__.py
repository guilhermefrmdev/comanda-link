from pathlib import Path

# Garante que a pasta do banco existe (o arquivo é criado pelo sqlite3 ao conectar)
raiz = Path(__file__).resolve().parent.parent
(raiz / "database").mkdir(exist_ok=True)

# Garante que o json do cardapio esteja criado
caminho_json_cardapio = raiz / "database" / "cardapio.json"

if not caminho_json_cardapio.is_file():
    with open(caminho_json_cardapio, "w") as json:
        pass