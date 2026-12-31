# Projeto: Sistema PCP Têxtil

Sistema web para lançamento, planejamento e acompanhamento da produção têxtil.

## Tecnologias
- Python (Flask)
- HTML/CSS/JavaScript
- SQLite
- Pandas (para importar planilha)

## Como usar

1. Instale as dependências:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. (Opcional) Importe a planilha de produção — aba `BD` com as colunas
   Data, Unidade, Meta e Realizado:
```bash
python backend/import_excel.py caminho/para/planilha.xlsx
```
Sem argumento, ele procura `data/0904.xlsm.xlsx`. O banco
`backend/db.sqlite3` é criado automaticamente, aqui e ao subir o servidor.

3. Execute o servidor:
```bash
python backend/app.py
```

4. Acesse no navegador: http://localhost:5000
   O Flask serve a página e a API (`GET`/`POST /dados`) na mesma origem.

## Testes

```bash
cd backend && python -m unittest
```

## Configuração

Variáveis de ambiente: `PORT` (padrão 5000), `PCP_DATABASE` (caminho do
SQLite), `CORS_ORIGINS` (origens liberadas, separadas por vírgula; só
necessário se o frontend ficar em outro domínio) e `FLASK_DEBUG=1` para
desenvolvimento local. Não use o modo debug em produção.

## Hospedagem

Um serviço Python (ex.: PythonAnywhere) roda o backend e já serve o
frontend junto. Se o frontend for para o GitHub Pages, defina
`CORS_ORIGINS` com o domínio da página e ajuste o endereço da API em
`frontend/script.js`.
