# EOQ - Lote Economico de Pedido (Minimizacao de Custo de Estoque)

Sistema full stack que, a partir de dados da persona (gestor de compras), calcula e recomenda
o lote economico de pedido (EOQ) que minimiza o custo total anual de estoque (pedido + manutencao),
com justificativa matematica (derivadas de 1a e 2a ordem).

## Descricao

- **Problema real:** minimizar o custo total de estoque de um item com demanda constante.
- **Funcao objetivo:** `TC(q) = (D/q)*S + (q/2)*H`, dominio `q > 0`.
- **Solucao otima:** `q* = sqrt(2*D*S/H)` (minimo, pois `TC''(q) > 0`).
- **Custo minimo:** `TC* = sqrt(2*D*S*H)`.

## Requisitos

- Python 3.11+
- Node.js 18+
- npm

## Instalacao e execucao

### Backend (FastAPI)

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API disponivel em http://localhost:8000 (docs em /docs).

### Frontend (React/Vite)

```bash
cd frontend
npm install
npm run dev
```

Frontend em http://localhost:5173 (proxy /api -> backend).

### Testes

```bash
cd backend
pytest -q
```

## Exemplos de uso

1. Abra o frontend, aba "Otimizar", informe D=1000, S=50, H=2.
2. Clique "Calcular otimo": q* ~ 223.61, TC* ~ 447.21.
3. Aba "Ajustar demanda": envie `data/sales_sample.csv` para estimar D.
4. Aba "Historico": liste/exclua cenarios salvos.
5. Aba "Como a solucao foi escolhida": justificativa matematica e referencias.

### API (curl)

```bash
curl -X POST http://localhost:8000/api/optimize \
  -H "Content-Type: application/json" \
  -d '{"D":1000,"S":50,"H":2,"eps":0.05}'
```

## Estrutura do banco/arquivos

- SQLite: `backend/eoq.db` (tabelas `scenarios`, `sales_data`).
- Export/import de dados via CSV na aba "Ajustar demanda" (endpoint `/api/fit-demand`).
- Cenarios persistidos em `scenarios` com parametros e resultado (JSON).

## Reproducao dos experimentos com SymPy

O modulo `backend/app/optimization.py` usa SymPy para:
- definir `TC(q)` simbolicamente;
- calcular `TC'(q)` e `TC''(q)`;
- resolver `TC'(q)=0` para obter `q*`;
- avaliar `TC''(q*)` para classificar o ponto critico.

Execute `pytest` para reproduzir os testes de derivadas, ponto critico, classificacao, dominio e sensibilidade.

## Licenca

MIT License. Veja `LICENSE`.

## Referencias cientificas

1. Erlenkotter, D. (1990). Ford Whitman Harris and the Economic Order Quantity Model. Operations Research, 38(6), 937-946. DOI: 10.1287/opre.38.6.937
2. Andriolo, A., Battini, D., Grubbstrom, R. W., Persona, A. & Sgarbossa, F. (2014). A century of evolution from Harris's basic lot size model. International Journal of Production Economics, 155, 16-38. DOI: 10.1016/j.ijpe.2014.01.013
3. Harris, F. W. (1913). How many parts to make at once. Factory, The Magazine of Management.
4. Wilson, R. H. (1934). A scientific routine for stock control. Harvard Business Review, 13(1), 116-128.
5. Silver, E. A., Pyke, D. F. & Thomas, D. J. (2016). Inventory and Production Management in Supply Chains. CRC Press.
