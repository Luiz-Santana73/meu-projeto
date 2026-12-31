import os
import tempfile
import unittest

# banco temporário antes de importar o app
_fd, _db = tempfile.mkstemp(suffix=".sqlite3")
os.close(_fd)
os.environ["PCP_DATABASE"] = _db

from app import app  # noqa: E402


class TestDados(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_pagina_inicial(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_inserir_e_listar(self):
        r = self.client.post("/dados", json={
            "data": "2026-12-30", "unidade": "Tecelagem", "meta": 100, "realizado": 95.5})
        self.assertEqual(r.status_code, 201)
        dados = self.client.get("/dados").get_json()
        self.assertTrue(any(d["unidade"] == "Tecelagem" and d["realizado"] == 95.5 for d in dados))

    def test_rejeita_invalido(self):
        for payload in (None, {}, {"data": "30/12/2026", "unidade": "X", "meta": 1, "realizado": 1},
                        {"data": "2026-12-30", "unidade": " ", "meta": 1, "realizado": 1},
                        {"data": "2026-12-30", "unidade": "X", "meta": -1, "realizado": 1},
                        {"data": "2026-12-30", "unidade": "X", "meta": "abc", "realizado": 1}):
            r = self.client.post("/dados", json=payload)
            self.assertEqual(r.status_code, 400, payload)
            self.assertIn("erro", r.get_json())


if __name__ == "__main__":
    unittest.main()
