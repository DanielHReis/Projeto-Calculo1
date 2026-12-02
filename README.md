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

1. Abra o frontend, aba "Otimizar", informe D=153.75, S=50, H=2 (dados reais do dataset, ver secao Dataset).
2. Clique "Calcular otimo": q* ~ 87.68, TC* ~ 175.36 (R$/mes).
3. Aba "Ajustar demanda": envie `data/sales_real.csv` para estimar D a partir do historico real.
4. Aba "Historico": liste/exclua cenarios salvos.
5. Aba "Como a solucao foi escolhida": justificativa matematica e referencias.

### API (curl)

```bash
curl -X POST http://localhost:8000/api/optimize \
  -H "Content-Type: application/json" \
  -d '{"D":153.75,"S":50,"H":2,"eps":0.05}'
```

## Dataset (dados reais)

O historico de vendas usado no relatorio e no sistema vem de um **dataset publico do Kaggle**:

- **Fonte:** Wellness Pharmacy Sales Analysis - https://www.kaggle.com/datasets/michaelhakim/wellness-pharmacy-sales-analysis
- **Licenca:** CC0 (Public Domain)
- **Conteudo:** vendas de um sistema de ponto de venda de farmacia (2014-2019), agregadas por classe ATC.
- **Uso neste projeto:** classe `M01AB` (anti-inflamatórios nao esteroides), a de menor variabilidade (CV 14,6%) entre as oito classes - a mais proxima do pressuposto de demanda constante do EOQ.

Arquivos em `data/`:

- `sales_monthly.csv` - arquivo bruto publicado na fonte (nao alterado).
- `sales_real.csv` - serie mensal tratada (`period,quantity`, 68 meses, 2014-01 a 2019-09), gerado pelo script abaixo.
- `prepare_dataset.py` - agrega/filtra a classe `M01AB`, excluindo dois periodos problematicos documentados no proprio script: `2017-01` (valor zerado na fonte, inconsistente com o arquivo diario da mesma origem) e `2019-10` (mes parcial, dados ate 08/10/2019).

Para regenerar `sales_real.csv` a partir do bruto:

```bash
python data/prepare_dataset.py
```

## Estrutura do banco/arquivos

- SQLite: `backend/eoq.db` (tabelas `scenarios`, `sales_data`).
- Dados reais: `data/sales_real.csv` (68 meses de vendas, gerado por `data/prepare_dataset.py`).
- Relatorio: `docs/relatorio.pdf` (gerado por `docs/generate_report.py`).
- Cenarios persistidos em `scenarios` com parametros e resultado (JSON).

## Importar/exportar dados (CSV)

- **Importar (demanda):** aba "Ajustar demanda", envie um CSV com a coluna `quantity`
  (tambem aceita `quantidade`, `demand`, `demanda`, `q`; coluna `period` e opcional e
  armazenada na tabela `sales_data`). Via API: `POST /api/fit-demand` (multipart com o
  campo `file`).
- **Exportar cenario:** aba "Historico", botao "Exportar" (ou
  `GET /api/scenarios/{id}/export`), que baixa um CSV com D, S, H, q*, TC* e
  classificacao do cenario.
- **Exportar todos os cenarios:** `GET /api/scenarios` retorna JSON com todos os
  cenarios salvos (parametros e resultado).

## Endpoints

| Metodo | Rota | Descricao |
| --- | --- | --- |
| GET | `/api/health` | Status do servico |
| POST | `/api/optimize` | Calcula EOQ (q*, TC*, derivadas, sensibilidade, fronteira, ganho) |
| POST | `/api/epq` | Variante EPQ (producao) |
| POST | `/api/fit-demand` | Upload de CSV e estimativa de D |
| GET/POST | `/api/scenarios` | Lista/cria cenarios |
| GET/DELETE | `/api/scenarios/{id}` | Consulta/exclui cenario |
| GET | `/api/scenarios/{id}/export` | Exporta cenario em CSV |

## Reproducao dos experimentos com SymPy

O modulo `backend/app/optimization.py` usa SymPy para:
- definir `TC(q)` simbolicamente;
- calcular `TC'(q)` e `TC''(q)`;
- resolver `TC'(q)=0` para obter `q*`;
- avaliar `TC''(q*)` para classificar o ponto critico.

Execute `pytest` para reproduzir os testes de derivadas, ponto critico, classificacao, dominio e sensibilidade.

Para regenerar o relatorio em PDF (le `data/sales_real.csv`, o mesmo dado do sistema):

```bash
pip install -r backend/requirements.txt
python data/prepare_dataset.py    # regenera data/sales_real.csv (opcional)
python docs/generate_report.py    # gera docs/relatorio.pdf
```

## Licenca

MIT License. Veja `LICENSE`.

## Referencias cientificas

1. Erlenkotter, D. (1990). Ford Whitman Harris and the Economic Order Quantity Model. Operations Research, 38(6), 937-946. DOI: 10.1287/opre.38.6.937
2. Andriolo, A., Battini, D., Grubbstrom, R. W., Persona, A. & Sgarbossa, F. (2014). A century of evolution from Harris's basic lot size model. International Journal of Production Economics, 155, 16-38. DOI: 10.1016/j.ijpe.2014.01.013
3. Harris, F. W. (1913). How many parts to make at once. Factory, The Magazine of Management.
4. Wilson, R. H. (1934). A scientific routine for stock control. Harvard Business Review, 13(1), 116-128.
5. Silver, E. A., Pyke, D. F. & Thomas, D. J. (2016). Inventory and Production Management in Supply Chains. CRC Press.

## Referencia do dataset

6. HAKIM, M. Wellness Pharmacy Sales Analysis (dataset). Kaggle, licenca CC0. https://www.kaggle.com/datasets/michaelhakim/wellness-pharmacy-sales-analysis
