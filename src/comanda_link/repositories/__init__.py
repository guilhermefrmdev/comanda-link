from pathlib import Path

# Garante que a pasta do banco existe (o arquivo é criado pelo sqlite3 ao conectar)
raiz = Path(__file__).resolve().parent.parent
(raiz / "database").mkdir(exist_ok=True)