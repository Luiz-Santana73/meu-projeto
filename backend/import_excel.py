"""Importa a planilha de produção para o SQLite.

Uso:
    python backend/import_excel.py [caminho-da-planilha.xlsx]

Sem argumento, procura ``data/0904.xlsm.xlsx`` na raiz do projeto.
A planilha precisa ter a aba ``BD`` com as colunas Data, Unidade, Meta e
Realizado. Linhas inválidas são puladas e contadas no relatório final.
"""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
PLANILHA_PADRAO = BASE_DIR.parent / "data" / "0904.xlsm.xlsx"
DATABASE = BASE_DIR / "db.sqlite3"
COLUNAS = ["Data", "Unidade", "Meta", "Realizado"]


def importar(planilha, database=DATABASE):
    df = pd.read_excel(planilha, sheet_name="BD")
    faltando = [c for c in COLUNAS if c not in df.columns]
    if faltando:
        raise ValueError(f"Colunas faltando na aba BD: {', '.join(faltando)}")

    registros, puladas = [], 0
    for _, row in df.iterrows():
        try:
            data = pd.to_datetime(row["Data"]).date().isoformat()
            unidade = str(row["Unidade"]).strip()
            meta = float(row["Meta"])
            realizado = float(row["Realizado"])
            if not unidade or unidade.lower() == "nan":
                raise ValueError("unidade vazia")
        except (ValueError, TypeError):
            puladas += 1
            continue
        registros.append((data, unidade, meta, realizado))

    with closing(sqlite3.connect(database)) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS producao (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TEXT NOT NULL,
                unidade TEXT NOT NULL,
                meta REAL NOT NULL,
                realizado REAL NOT NULL
            )
            """
        )
        conn.executemany(
            "INSERT INTO producao (data, unidade, meta, realizado) VALUES (?, ?, ?, ?)",
            registros,
        )
    return len(registros), puladas


def main():
    planilha = Path(sys.argv[1]) if len(sys.argv) > 1 else PLANILHA_PADRAO
    if not planilha.exists():
        print(f"Planilha não encontrada: {planilha}")
        return 1
    importadas, puladas = importar(planilha)
    print(f"Importadas {importadas} linhas; {puladas} puladas por dados inválidos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
