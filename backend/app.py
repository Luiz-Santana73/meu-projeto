"""Backend do Sistema PCP Têxtil.

Serve o frontend em ``/`` e a API em ``/dados``, na mesma origem.
Configuração por variável de ambiente:
- ``PCP_DATABASE``: caminho do SQLite (padrão: ``db.sqlite3`` ao lado deste arquivo)
- ``CORS_ORIGINS``: origens liberadas separadas por vírgula (padrão: nenhuma,
  porque o frontend é servido pelo próprio Flask)
- ``FLASK_DEBUG=1``: liga o modo debug (nunca em produção)
- ``PORT``: porta do servidor (padrão: 5000)
"""

import os
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"
DATABASE = os.environ.get("PCP_DATABASE", str(BASE_DIR / "db.sqlite3"))

app = Flask(__name__)

_origens = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
if _origens:
    CORS(app, origins=_origens)


def conectar():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(conectar()) as conn, conn:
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


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:arquivo>")
def frontend(arquivo):
    return send_from_directory(FRONTEND_DIR, arquivo)


@app.route("/dados", methods=["GET"])
def get_dados():
    with closing(conectar()) as conn:
        resultados = conn.execute(
            "SELECT id, data, unidade, meta, realizado FROM producao"
            " ORDER BY data DESC, id DESC LIMIT 100"
        ).fetchall()
    return jsonify([dict(row) for row in resultados])


def validar_dado(dados):
    """Retorna (registro_limpo, erro). Um dos dois é sempre None."""
    if not isinstance(dados, dict):
        return None, "Envie um JSON com data, unidade, meta e realizado."
    faltando = [c for c in ("data", "unidade", "meta", "realizado") if dados.get(c) in (None, "")]
    if faltando:
        return None, f"Campos faltando: {', '.join(faltando)}."
    try:
        data = date.fromisoformat(str(dados["data"])).isoformat()
    except ValueError:
        return None, "Data inválida; use o formato AAAA-MM-DD."
    unidade = str(dados["unidade"]).strip()
    if not unidade:
        return None, "Unidade não pode ficar vazia."
    try:
        meta = float(dados["meta"])
        realizado = float(dados["realizado"])
    except (TypeError, ValueError):
        return None, "Meta e realizado precisam ser números."
    if meta < 0 or realizado < 0:
        return None, "Meta e realizado não podem ser negativos."
    return {"data": data, "unidade": unidade, "meta": meta, "realizado": realizado}, None


@app.route("/dados", methods=["POST"])
def inserir_dado():
    registro, erro = validar_dado(request.get_json(silent=True))
    if erro:
        return jsonify({"erro": erro}), 400
    with closing(conectar()) as conn, conn:
        cursor = conn.execute(
            "INSERT INTO producao (data, unidade, meta, realizado) VALUES (?, ?, ?, ?)",
            (registro["data"], registro["unidade"], registro["meta"], registro["realizado"]),
        )
    return jsonify({"status": "ok", "id": cursor.lastrowid}), 201


init_db()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
