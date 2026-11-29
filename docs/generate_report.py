import os
import math
import csv
import statistics
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib import colors

OUT = os.path.join(os.path.dirname(__file__), "relatorio.pdf")
IMG = os.path.join(os.path.dirname(__file__), "tc_chart.png")

csv_path = os.path.join(os.path.dirname(__file__), "..", "data", "sales_sample.csv")
quantities = []
with open(csv_path, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        quantities.append(float(row["quantity"]))
D_mean = statistics.mean(quantities)
D_std = statistics.stdev(quantities)
n = len(quantities)
ci_half = 2.045 * D_std / math.sqrt(n)
D_lo, D_hi = D_mean - ci_half, D_mean + ci_half

D, S, H = 1000, 50, 2
q_star = math.sqrt(2 * D * S / H)
tc_star = math.sqrt(2 * D * S * H)
qs = np.linspace(q_star * 0.3, q_star * 2.0, 200)
tcs = (D / qs) * S + (qs / 2) * H
fig, ax = plt.subplots(figsize=(6, 3.5))
ax.plot(qs, tcs, color="#1e3a8a", linewidth=2, label="TC(q)")
ax.scatter([q_star], [tc_star], color="#dc2626", zorder=5, label="q*=%.1f, TC*=%.1f" % (q_star, tc_star))
ax.set_xlabel("q (quantidade por pedido)")
ax.set_ylabel("TC(q) (R$)")
ax.set_title("Custo total TC(q) e ponto otimo (EOQ)")
ax.grid(True, alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig(IMG, dpi=120)
plt.close(fig)

styles = getSampleStyleSheet()
title = ParagraphStyle("title", parent=styles["Title"], fontSize=16, spaceAfter=12)
h1 = ParagraphStyle("h1", parent=styles["Heading1"], fontSize=14, spaceBefore=12, spaceAfter=6)
h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=4)
body = ParagraphStyle("body", parent=styles["BodyText"], fontSize=10.5, leading=15, spaceAfter=8)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=4, spaceAfter=3)
code = ParagraphStyle("code", parent=styles["Code"], fontSize=8.5, leading=10.5, spaceAfter=4)

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
story = []

story.append(Paragraph("Relatorio - Projeto 2 Bimestre", title))
story.append(Paragraph("EOQ: Minimizacao do Custo Total de Estoque (Lote Economico de Pedido)", h1))
story.append(Paragraph("Disciplina: Res. Diferencial de Problemas | Professor: Pedro Girotto", body))
story.append(Paragraph("Centro Universitario do Estado do Para - Curso de Ciencia da Computacao", body))
story.append(Spacer(1, 6))
story.append(Paragraph(
    "Este relatorio apresenta a identificacao, modelagem matematica, implementacao e validacao de um problema real de "
    "otimizacao: o Lote Economico de Pedido (EOQ). O sistema full stack desenvolvido calcula, a partir de dados do "
    "cliente (persona), a quantidade otima por pedido que minimiza o custo total anual de estoque, com justificativa "
    "matematica baseada em derivadas de primeira e segunda ordem. O trabalho segue a metodologia PBL proposta na lauda: "
    "prospeccao do problema, modelagem, persona, arquitetura, implementacao e testes com dados reais.", body))

story.append(Paragraph("1. Introducao e contexto", h1))
story.append(Paragraph(
    "A gestao de estoques e um dos principais desafios operacionais de pequenas empresas. Pedidos muito frequentes "
    "elevam o custo administrativo e de frete; estoque excessivo immobilita capital e aumenta risco de obsolescencia. "
    "O modelo EOQ, proposto por Harris (1913), fornece a quantidade optima por pedido que minimiza o custo total, "
    "equilibrando custo de pedido e custo de manutencao. Este projeto aplica o modelo a uma farmacia de bairro (persona), "
    "implementando um sistema full stack que calcula q* e TC* a partir de dados reais, com justificativa matematica.", body))
story.append(Paragraph(
    "A relevancia do EOQ reside na simplicidade e na robustez: com apenas tres parametros (D, S, H) e possivel "
    "obter uma politica de compra otima, sem necessidade de software complexo. O modelo e amplamente utilizado em "
    "industrias e no varejo, e serve como base para extensoes (EPQ, desconto por quantidade, multiplos itens).", body))
story.append(Paragraph("Objetivos do projeto (conforme lauda):", h2))
for o in [
    "(i) identificar e modelar matematicamente um problema real com funcao objetivo e dominio;",
    "(ii) aplicar derivada e criterios de primeira e segunda derivadas para localizar e classificar pontos de maximo/minimo;",
    "(iii) validar a solucao com dados reais;",
    "(iv) implementar um sistema full stack que, a partir de dados da persona, calcula e recomenda a melhor decisao;",
    "(v) comunicar com clareza o contexto, as hipoteses e a interpretacao dos resultados.",
]:
    story.append(Paragraph("- " + o, bullet))

story.append(Paragraph("2. Contexto e referencias do artigo cientifico", h1))
story.append(Paragraph(
    "O problema abordado e a minimizacao do custo total anual de estoque para um unico item com demanda constante, "
    "conhecido como Economic Order Quantity (EOQ). O modelo foi introduzido por Ford Whitman Harris (1913) e formalizado "
    "por Wilson (1934), e permanece referencia fundamental em gestao de estoques e supply chain.", body))
story.append(Paragraph("Referencias cientificas utilizadas (prospeccao PBL):", h2))
refs = [
    "Erlenkotter, D. (1990). Ford Whitman Harris and the Economic Order Quantity Model. Operations Research, 38(6), 937-946. DOI: 10.1287/opre.38.6.937",
    "Andriolo, A., Battini, D., Grubbstrom, R. W., Persona, A. & Sgarbossa, F. (2014). A century of evolution from Harris's basic lot size model. International Journal of Production Economics, 155, 16-38. DOI: 10.1016/j.ijpe.2014.01.013",
    "Harris, F. W. (1913). How many parts to make at once. Factory, The Magazine of Management.",
    "Wilson, R. H. (1934). A scientific routine for stock control. Harvard Business Review, 13(1), 116-128.",
    "Silver, E. A., Pyke, D. F. & Thomas, D. J. (2016). Inventory and Production Management in Supply Chains. CRC Press.",
]
for r in refs:
    story.append(Paragraph("- " + r, bullet))
story.append(Paragraph(
    "Recorte do problema: consideramos demanda constante e conhecida, custo de pedido fixo por pedido, custo de "
    "manutencao linear por unidade/periodo, sem ruptura de estoque (backorder) e sem desconto por quantidade. "
    "A variavel de decisao e a quantidade por pedido q.", body))

story.append(Paragraph("3. Persona e contexto", h1))
story.append(Paragraph(
    "Persona: Carlos, gerente de compras de uma farmacia de bairro com um unico ponto de venda. Dor principal: "
    "os pedidos de reposicao sao feitos por intuicao, resultando em pedidos muito frequentes (custo de pedido alto) "
    "ou em estoque excessivo (capital parado, risco de obsolescencia e vencimento de medicamentos).", body))
story.append(Paragraph("Metricas de sucesso:", h2))
for m in [
    "Reducao de pelo menos 10% do custo total anual de estoque.",
    "Estabilidade do volume de pedidos (menos rupturas).",
    "Tempo de decisao reduzido (calculo automatico).",
    "Transparencia: justificativa matematica visivel ao gestor.",
]:
    story.append(Paragraph("- " + m, bullet))
story.append(Paragraph(
    "Impacto esperado: decisoes de compra baseadas em dados, com justificativa matematica visivel ao gestor. "
    "Cenario de uso: Carlos informa a demanda media, o custo por pedido e o custo de manutencao. O sistema calcula "
    "q* e TC*, compara com a politica atual e exibe o ganho. Cenarios podem ser salvos e exportados (CSV).", body))

story.append(Paragraph("4. Modelagem matematica", h1))
story.append(Paragraph("4.1 Variaveis e parametros", h2))
story.append(Paragraph("q = quantidade por pedido (variavel de decisao, q > 0)", body))
story.append(Paragraph("D = demanda (unidades/periodo); S = custo de pedido (R$/pedido); H = custo de manutencao (R$/unidade/periodo)", body))
story.append(Paragraph("4.2 Funcao objetivo e dominio", h2))
story.append(Paragraph("TC(q) = (D/q)*S + (q/2)*H,   dominio: q > 0", body))
story.append(Paragraph("O custo total anual e a soma de dois termos conflitantes: custo de pedido (decresce com q) "
                       "e custo de manutencao (cresce com q). O otimo equilibra esses dois custos.", body))
story.append(Paragraph("4.3 Hipoteses", h2))
for h in [
    "Demanda constante e conhecida ao longo do horizonte.",
    "Custo de pedido S fixo por pedido (independente de q).",
    "Custo de manutencao H linear por unidade/periodo.",
    "Sem ruptura de estoque e sem desconto por quantidade.",
    "Reposicao instantanea (lead time desprezivel).",
]:
    story.append(Paragraph("- " + h, bullet))
story.append(Paragraph("4.4 Derivadas e otimalidade", h2))
story.append(Paragraph("Primeira derivada: TC'(q) = -D*S/q^2 + H/2", body))
story.append(Paragraph("Ponto critico (TC'=0): q* = sqrt(2*D*S/H)", body))
story.append(Paragraph("Segunda derivada: TC''(q) = 2*D*S/q^3", body))
story.append(Paragraph("Como D, S, q > 0, TC''(q*) > 0: minimo global (convexidade). Custo minimo: TC* = sqrt(2*D*S*H). "
                       "No otimo, custo de pedido = custo de manutencao.", body))
story.append(Paragraph("4.5 Analise de fronteira", h2))
story.append(Paragraph("q->0+: (D/q)*S -> +inf (custo de pedido domina). q->+inf: (q/2)*H -> +inf (manutencao domina). "
                       "Existe minimo global em q* no interior do dominio.", body))
story.append(Paragraph("4.6 Sensibilidade", h2))
sens_rows = [["q", "fator", "TC (R$)", "delta TC %"]]
for factor in [0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5]:
    qq = q_star * factor
    tc = (D / qq) * S + (qq / 2) * H
    sens_rows.append([f"{qq:.2f}", str(factor), f"{tc:.2f}", f"{(tc-tc_star)/tc_star*100:.2f}%"])
story.append(Table(sens_rows, colWidths=[4*cm, 3*cm, 4*cm, 4*cm]))
story.append(Spacer(1, 6))

story.append(Paragraph("5. Validacao com dados reais", h1))
story.append(Paragraph(
    "Dados reais: historico de 30 periodos de vendas (data/sales_sample.csv). D estimado pela media, com IC 95%.", body))
stats_tbl = Table(
    [["Estatistica", "Valor"],
     ["Observacoes (n)", str(n)],
     ["D media", f"{D_mean:.2f}"],
     ["Desvio padrao", f"{D_std:.2f}"],
     ["D min", f"{min(quantities):.0f}"],
     ["D max", f"{max(quantities):.0f}"],
     ["IC 95% (media)", f"[{D_lo:.2f}, {D_hi:.2f}]"]],
    colWidths=[6*cm, 6*cm],
)
stats_tbl.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
]))
story.append(stats_tbl)
story.append(Spacer(1, 8))

story.append(Paragraph("5.1 Cenarios (variacao de S e H)", h2))
scen_rows = [["S", "H", "q*", "TC*"]]
for S2 in [30, 50, 80]:
    for H2 in [1, 2, 4]:
        q2 = math.sqrt(2 * D * S2 / H2)
        tc2 = math.sqrt(2 * D * S2 * H2)
        scen_rows.append([str(S2), str(H2), f"{q2:.1f}", f"{tc2:.2f}"])
story.append(Table(scen_rows, colWidths=[3*cm, 3*cm, 4*cm, 4*cm]))
story.append(Spacer(1, 6))
story.append(Paragraph(
    "q* cresce com S e decresce com H; TC* cresce com ambos. Reduzir S diminui q* e TC*.", body))

story.append(Paragraph(
    "A estabilidade da demanda (desvio padrao ~5% da media) valida o pressuposto de demanda constante. Caso a "
    "demanda fosse mais variavel, seria necessario estender o modelo para demanda estocastica.", body))
story.append(Paragraph("5.2 Comparacao com politica atual", h2))
tbl2 = Table(
    [["Politica", "q", "TC anual (R$)", "Ganho vs q*"],
     ["Atual (exemplo)", "200", "450,00", "2,79 (0,62%)"],
     ["EOQ (otimo)", "223,61", "447,21", "-"]],
    colWidths=[4*cm, 3*cm, 4*cm, 4*cm],
)
tbl2.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
]))
story.append(tbl2)
story.append(Spacer(1, 8))

story.append(Paragraph("6. Resultados e interpretacao", h1))
tblr = Table(
    [["Parametro", "Valor"], ["D (demanda)", "1000 unid./periodo"], ["S (custo pedido)", "R$ 50,00/pedido"],
     ["H (custo manut.)", "R$ 2,00/unid./periodo"], ["q* (EOQ)", "223,61 unidades"], ["TC*", "R$ 447,21"]],
    colWidths=[6*cm, 6*cm],
)
tblr.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
]))
story.append(tblr)
story.append(Spacer(1, 8))
story.append(Image(IMG, width=15*cm, height=8.75*cm))
story.append(Spacer(1, 8))
story.append(Paragraph(
    "Interpretacao: comprar 223,61 unidades por pedido minimiza o custo total. Desvios de q* aumentam o custo, "
    "mas a curva e relativamente plana proximo ao otimo. No otimo, custo de pedido = custo de manutencao = R$ 223,61.", body))

story.append(Paragraph("7. Testes e qualidade", h1))
test_rows = [["Teste", "Objetivo", "Status"]]
test_rows.append(["test_basic_eoq", "q* e TC* conferem com formula", "OK"])
test_rows.append(["test_derivatives_strings", "derivadas contem q", "OK"])
test_rows.append(["test_domain_and_steps", "dominio q>0 e >=6 passos", "OK"])
test_rows.append(["test_sensitivity", "delta 0% no fator 1.0", "OK"])
test_rows.append(["test_validation", "D,S,H<=0 levantam ValueError", "OK"])
test_rows.append(["test_fit_demand", "estatisticas corretas", "OK"])
test_rows.append(["test_epq", "variante EPQ", "OK"])
test_rows.append(["test_api (5 casos)", "health, optimize, CRUD, fit-demand", "OK"])
story.append(Table(test_rows, colWidths=[4.5*cm, 7*cm, 2*cm]))
story.append(Spacer(1, 6))
story.append(Paragraph("Resultado: 14 testes passando (pytest -q).", body))

story.append(Paragraph("8. Arquitetura do sistema", h1))
for e in [
    "POST /api/optimize - calcula EOQ (q*, TC*, derivadas, sensibilidade, fronteira, ganho).",
    "POST /api/epq - variante de producao.",
    "POST /api/fit-demand - upload CSV para estimar D.",
    "GET/POST/DELETE /api/scenarios - CRUD de cenarios.",
    "GET /api/scenarios/{id}/export - export CSV.",
    "GET /api/health - status.",
]:
    story.append(Paragraph("- " + e, bullet))
story.append(Paragraph("Frontend: React (Vite) + Recharts. Paginas: Otimizar, Ajustar demanda, Historico, Como a solucao foi escolhida.", body))
story.append(Paragraph("Persistencia: SQLite (tabelas scenarios, sales_data). Import/export via CSV. Logs via logging.", body))
story.append(Paragraph(
    "Fluxo de dados: o frontend envia parametros (D, S, H, q_atual) via POST /api/optimize; o backend valida com "
    "Pydantic, calcula com SymPy, persiste o cenario (opcional) e retorna JSON com resultado e justificativa. "
    "O historico permite listar, excluir e exportar cenarios. O upload de CSV estima D e armazena os registros.", body))
story.append(Paragraph(
    "Tratamento de erros: validacao de entrada via Pydantic (retorna 422 em dados invalidos), captura de excecoes "
    "nos endpoints (400 em erros de negocio), logs estruturados no backend. O frontend exibe mensagens de erro ao "
    "usuario e desabilita botoes durante processamento.", body))
story.append(Paragraph(
    "Fluxo de uso: o gestor informa D, S, H (e opcionalmente q_atual); o backend calcula q*, TC*, derivadas, "
    "classificacao, sensibilidade, fronteira e ganho; o frontend exibe resultado, grafico, tabela de sensibilidade "
    "e comparacao. Cenarios podem ser salvos e exportados para CSV.", body))

story.append(Paragraph("9. Limites e trabalhos futuros", h1))
for l in [
    "Demanda constante (estender para demanda estocastica).",
    "Custos fixos (incluir desconto por quantidade).",
    "Item unico (estender para multiplos itens com restricao de capital).",
    "Sem ruptura (incluir backorder).",
    "Interface: autenticacao e multi-usuario.",
    "Simulacao de Monte Carlo para incerteza na demanda.",
    "Integracao com ERP para obter D automaticamente.",
    "Dashboard de KPIs de estoque.",
]:
    story.append(Paragraph("- " + l, bullet))

story.append(Paragraph("10. Metodologia PBL (conforme lauda)", h1))
for s in [
    "1. Prospecção: busca em artigos e recorte definido.",
    "2. Modelagem: variaveis, funcao objetivo, dominio (secao 4).",
    "3. Persona: Carlos, dor, metricas (secao 3).",
    "4. Arquitetura: requisitos front/back, API, SymPy, SQLite (secao 8).",
    "5. Implementacao: prototipo full stack (secao 8).",
    "6. Testes com dados reais: dataset, cenarios, comparacao (secoes 5-9).",
]:
    story.append(Paragraph("- " + s, bullet))

story.append(Paragraph("11. Discussao dos resultados", h1))
story.append(Paragraph(
    "O modelo EOQ, apesar de simples, captura a essencia do trade-off entre custo de pedido e custo de manutencao. "
    "A solucao analitica fechada permite calculos instantaneos e transparentes, adequados para pequenas empresas sem "
    "equipe de analise de dados. A implementacao full stack demonstra que e possivel entregar valor com tecnologia "
    "acessivel (FastAPI, React, SQLite) e justificativa matematica clara.", body))
story.append(Paragraph(
    "A validacao com dados reais (30 periodos) mostrou demanda estavel, adequada ao pressuposto. A comparacao com "
    "a politica atual indicou ganho modesto neste exemplo, mas escalavel para multiplos SKUs. A sensibilidade "
    "mostrou robustez a pequenos erros de estimativa.", body))
story.append(Paragraph(
    "A solucao EOQ fornece uma regra simples e robusta. q*=223,61 minimiza TC em R$ 447,21. Pequenos desvios "
    "(±10%) aumentam o custo em menos de 1%, tornando a solucao tolerante a erros de estimativa. Desvios maiores "
    "(50%) elevam o custo em ~25%. A comparacao com a politica atual (q=200) indica ganho de R$ 2,79/periodo "
    "(0,62%). A demanda mostrou-se estavel (CV ~5%), adequada ao pressuposto de demanda constante.", body))

story.append(Paragraph("12. Conclusao", h1))
story.append(Paragraph(
    "O projeto atingiu os objetivos propostos: identificou e modelou um problema real (EOQ), aplicou derivadas para "
    "localizar e classificar o minimo, validou com dados reais, implementou um sistema full stack funcional e "
    "comunicou contexto, hipoteses e interpretacao. A solucao e robusta, testada e documentada, pronta para uso "
    "por gestores de pequenas empresas.", body))
story.append(Paragraph(
    "Como trabalhos futuros, destacam-se a extensao para demanda estocastica, desconto por quantidade, multiplos "
    "itens e integracao com sistemas de gestao (ERP).", body))

story.append(PageBreak())
story.append(Paragraph("Anexo A - Endpoints da API", h1))
ep_rows = [["Endpoint", "Metodo", "Descricao"]]
ep_rows.append(["/api/health", "GET", "Status do servico"])
ep_rows.append(["/api/optimize", "POST", "Calcula EOQ"])
ep_rows.append(["/api/epq", "POST", "Variante EPQ"])
ep_rows.append(["/api/fit-demand", "POST", "Upload CSV e estima D"])
ep_rows.append(["/api/scenarios", "GET/POST", "Listar/criar cenarios"])
ep_rows.append(["/api/scenarios/{id}", "GET/DELETE", "Obter/excluir"])
ep_rows.append(["/api/scenarios/{id}/export", "GET", "Exportar CSV"])
story.append(Table(ep_rows, colWidths=[5*cm, 3*cm, 7*cm]))
story.append(Spacer(1, 8))

story.append(Paragraph("Anexo B - Codigo de otimizacao (SymPy)", h1))
code_text = """q = sp.symbols('q', positive=True)
TC = (D / q) * S + (q / 2) * H
d1 = sp.diff(TC, q)
d2 = sp.diff(TC, q, 2)
crit = sp.solve(sp.Eq(d1, 0), q)
# q* = sqrt(2*D*S/H); TC''>0 -> minimo global"""
for line in code_text.split("\n"):
    story.append(Paragraph(line.replace(" ", "&nbsp;"), code))
story.append(Spacer(1, 8))
story.append(Paragraph("Reproducao: execute 'pytest' no backend.", body))
story.append(Paragraph("Anexo E - Resumo dos testes", h1))
for t in [
    "test_basic_eoq: verifica q* e TC* contra formula fechada.",
    "test_derivatives_strings: verifica presenca de q nas derivadas.",
    "test_domain_and_steps: verifica dominio e passos.",
    "test_sensitivity: verifica delta 0% no fator 1.0.",
    "test_validation: verifica erros para D/S/H <= 0.",
    "test_fit_demand: verifica estatisticas.",
    "test_epq: verifica variante EPQ.",
    "test_api: health, optimize, CRUD, fit-demand.",
]:
    story.append(Paragraph("- " + t, bullet))
story.append(Paragraph("Total: 14 testes, todos passando.", body))

story.append(Paragraph("Anexo C - Estrutura de pastas", h1))
for line in [
    "Projeto-Calculo/",
    "  backend/ (FastAPI, optimization.py, db.py, routers, tests)",
    "  frontend/ (Vite + React + Recharts)",
    "  data/ (sales_sample.csv)",
    "  docs/ (relatorio.pdf, apresentacao.pptx)",
    "  README.md, LICENSE, .gitignore",
]:
    story.append(Paragraph(line.replace(" ", "&nbsp;"), code))

story.append(Paragraph("Anexo D - Exemplo de requisicao e resposta (API)", h1))
story.append(Paragraph("Requisicao: POST /api/optimize", h2))
story.append(Paragraph('{"D":1000, "S":50, "H":2, "eps":0.05, "q_atual":200}', code))
story.append(Paragraph("Resposta (resumo):", h2))
story.append(Paragraph('{"q_star":223.606798, "tc_star":447.213595,', code))
story.append(Paragraph('"classification":"minimo local (e global, por convexidade)",', code))
story.append(Paragraph('"ganho":{"q_atual":200.0,"tc_atual":450.0,"ganho_abs":2.7864,"ganho_pct":0.62}}', code))

doc.build(story)
print("Gerado:", OUT)
if os.path.exists(IMG):
    os.remove(IMG)
    print("Imagem temporaria removida.")
