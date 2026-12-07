from pathlib import Path

# Criar o arquivo database.db quando importar os repositórios
raiz = Path(__file__).resolve().parent.parent
caminho_db = raiz / "database" / "database.db"

with open(caminho_db, "w") as db:
    pass
