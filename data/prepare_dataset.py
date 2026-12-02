"""Gera data/sales_real.csv a partir do dataset publico do Kaggle.

Fonte (dataset original):
    Wellness Pharmacy Sales Analysis - Kaggle
    https://www.kaggle.com/datasets/michaelhakim/wellness-pharmacy-sales-analysis
    Licenca: CC0 (Public Domain)

O arquivo bruto `sales_monthly.csv` traz, para cada mes (2014-01 a 2019-10), a
quantidade vendida de medicamentos agrupados por classe ATC (colunas M01AB,
M01AE, N02BA, N02BE, N05B, N05C, R03, R06).

Tratamento aplicado aqui:
  * selecao da classe M01AB (anti-inflamatórios nao esteroides): foi a classe com
    menor variabilidade (CV 17%) entre as 8, portanto a mais proxima do
    pressuposto de demanda constante do modelo EOQ;
  * exclusao de dois periodos: 2017-01 (valor zerado no arquivo mensal publicado,
    inconsistente com o arquivo diario da mesma fonte) e 2019-10 (mes parcial,
    a serie diaria termina em 08/10/2019);
  * saida no formato longo `period,quantity`, aceito pelo endpoint /api/fit-demand
    e utilizado pelo relatorio (docs/generate_report.py).

Uso:
    python data/prepare_dataset.py
"""
from __future__ import annotations

import csv
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "sales_monthly.csv")
OUTPUT = os.path.join(HERE, "sales_real.csv")

CLASS = "M01AB"
# Motivos da exclusao (verificados contra o arquivo diario da mesma fonte):
#   2017-01-31: valor zerado no arquivo mensal publicado, embora o arquivo diario
#               da mesma fonte registre vendas reais no mes (inconsistencia da fonte);
#   2019-10-31: mes parcial (a serie diaria termina em 08/10/2019).
EXCLUDED_PERIODS = {
    "2017-01-31": "valor zerado na fonte (inconsistencia com o arquivo diario)",
    "2019-10-31": "mes parcial (dados ate 08/10/2019)",
}

DATASET_URL = "https://www.kaggle.com/datasets/michaelhakim/wellness-pharmacy-sales-analysis"


def main() -> None:
    with open(SOURCE, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["datum"] not in EXCLUDED_PERIODS]

    if not rows:
        raise SystemExit(f"Nenhuma linha valida em {SOURCE}")

    series = [(r["datum"][:7], float(r[CLASS])) for r in rows]
    values = [v for _, v in series]
    if any(v <= 0 for v in values):
        raise SystemExit("Ha valores <= 0 na serie; revise o tratamento.")

    with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period", "quantity"])
        for period, value in series:
            w.writerow([period, round(value, 2)])

    n = len(values)
    mean = st.mean(values)
    sd = st.stdev(values)
    print(f"Fonte:      {SOURCE}")
    print(f"Dataset:    {DATASET_URL} (CC0)")
    print(f"Classe:     {CLASS}")
    for period, reason in sorted(EXCLUDED_PERIODS.items()):
        print(f"Excluido:   {period} - {reason}")
    print(f"Saida:      {OUTPUT} ({n} linhas, period {series[0][0]} a {series[-1][0]})")
    print(f"n={n} | media={mean:.2f} | desvio={sd:.2f} | CV={sd / mean * 100:.1f}% "
          f"| min={min(values):.2f} | max={max(values):.2f}")
    print(f"q* (S=50, H=2) = {(2 * mean * 50 / 2) ** 0.5:.2f} | "
          f"TC* mensal = {(2 * mean * 50 * 2) ** 0.5:.2f} | "
          f"TC* anual = {12 * (2 * mean * 50 * 2) ** 0.5:.2f}")


if __name__ == "__main__":
    main()
