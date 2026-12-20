import sqlite3
from pathlib import Path

CAMINHO_PADRAO = Path(__file__).resolve().parent.parent / "database" / "database.db"

class EstoqueRepository:
    def __init__(self, caminho_db=CAMINHO_PADRAO):
        self.conexao = sqlite3.connect(caminho_db)
        self.conexao.execute(
            "CREATE TABLE IF NOT EXISTS estoque ("
            "ingrediente TEXT PRIMARY KEY, quantidade REAL NOT NULL)")
        self.conexao.commit()

    #SALVA UM INGREDIENTE COM A QUANTIDADE. SE JÁ EXISTIR, SUBSTITUI A QUANTIDADE.
    def salvar(self, ingrediente: str, quantidade: float):
        if quantidade < 0:
            raise ValueError("Quantidade não pode ser negativa!")
        self.conexao.execute(
            "INSERT OR REPLACE INTO estoque VALUES (?, ?)",
            (ingrediente, quantidade))
        self.conexao.commit()

    #BUSCA A QUANTIDADE DE UM INGREDIENTE. RETORNA None SE NÃO EXISTIR.
    def buscar(self, ingrediente: str):
        linha = self.conexao.execute(
            "SELECT quantidade FROM estoque WHERE ingrediente = ?",
            (ingrediente,)).fetchone()
        if linha is None:
            return None
        return linha[0]

    #LISTA TODO O ESTOQUE NO FORMATO {"INGREDIENTE": QUANTIDADE}.
    def listar(self):
        linhas = self.conexao.execute(
            "SELECT ingrediente, quantidade FROM estoque ORDER BY ingrediente").fetchall()
        return dict(linhas)

    #REMOVE UM INGREDIENTE. RETORNA True SE REMOVEU.
    def remover(self, ingrediente: str):
        cursor = self.conexao.execute(
            "DELETE FROM estoque WHERE ingrediente = ?", (ingrediente,))
        self.conexao.commit()
        return cursor.rowcount > 0