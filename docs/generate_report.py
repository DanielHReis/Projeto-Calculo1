from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
import os

OUT = os.path.join(os.path.dirname(__file__), "relatorio.pdf")

styles = getSampleStyleSheet()
title = ParagraphStyle("title", parent=styles["Title"], fontSize=16, spaceAfter=12)
h1 = ParagraphStyle("h1", parent=styles["Heading1"], fontSize=14, spaceBefore=12, spaceAfter=6)
h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=4)
body = ParagraphStyle("body", parent=styles["BodyText"], fontSize=10.5, leading=14, spaceAfter=6)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=4, spaceAfter=3)

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
story = []

story.append(Paragraph("Relatorio - Projeto 2 Bimestre", title))
story.append(Paragraph("EOQ: Minimizacao do Custo Total de Estoque (Lote Economico de Pedido)", h1))
story.append(Paragraph("Disciplina: Res. Diferencial de Problemas | Professor: Pedro Girotto", body))
story.append(Paragraph("Centro Universitario do Estado do Para - Curso de Ciencia da Computacao", body))
story.append(Spacer(1, 8))

# 1. Contexto e referencias
story.append(Paragraph("1. Contexto e referencias do artigo cientifico", h1))
story.append(Paragraph(
    "O problema abordado e a minimizacao do custo total anual de estoque para um unico item com demanda constante, "
    "conhecido como Economic Order Quantity (EOQ). O modelo foi introduzido por Ford Whitman Harris (1913) e formalizado "
    "por Wilson (1934), e permanece referencia em gestao de estoques.", body))
story.append(Paragraph("Referencias:", h2))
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
    "Recorte: consideramos demanda constante, custo de pedido fixo por pedido e custo de manutencao linear por unidade/periodo, "
    "sem ruptura de estoque (backorder) e sem desconto por quantidade.", body))

# 2. Persona
story.append(Paragraph("2. Persona e sua dor", h1))
story.append(Paragraph(
    "Persona: Carlos, gerente de compras de uma farmacia de bairro. Dor: pedidos muito frequentes elevam o custo de pedido, "
    "enquanto estoque excessivo immobilita capital e aumenta obsolescencia. Metricas de sucesso: reducao de pelo menos 10% "
    "do custo total de estoque. Impacto esperado: decisoes de compra baseadas em dados, com justificativa matematica.", body))

# 3. Modelagem matematica
story.append(Paragraph("3. Modelagem matematica", h1))
story.append(Paragraph("3.1 Variaveis de decisao e parametros", h2))
story.append(Paragraph("q = quantidade por pedido (variavel de decisao, q > 0)", body))
story.append(Paragraph("D = demanda (unidades/periodo), S = custo de pedido (R$/pedido), H = custo de manutencao (R$/unidade/periodo)", body))
story.append(Paragraph("3.2 Funcao objetivo e dominio", h2))
story.append(Paragraph("TC(q) = (D/q)*S + (q/2)*H,  dominio: q > 0", body))
story.append(Paragraph("3.3 Hipoteses", h2))
for h in [
    "Demanda constante e conhecida.",
    "Custo de pedido S fixo por pedido.",
    "Custo de manutencao H linear por unidade/periodo.",
    "Sem ruptura de estoque e sem desconto por quantidade.",
    "Reposicao instantanea.",
]:
    story.append(Paragraph("- " + h, bullet))
story.append(Paragraph("3.4 Derivadas e testes", h2))
story.append(Paragraph("Primeira derivada: TC'(q) = -D*S/q^2 + H/2", body))
story.append(Paragraph("Ponto critico: TC'(q)=0 => q* = sqrt(2*D*S/H)", body))
story.append(Paragraph("Segunda derivada: TC''(q) = 2*D*S/q^3", body))
story.append(Paragraph("Como D, S, q > 0, TC''(q*) > 0, logo o ponto critico e um minimo (global, por convexidade).", body))
story.append(Paragraph("Custo minimo: TC* = TC(q*) = sqrt(2*D*S*H)", body))
story.append(Paragraph("Sensibilidade: a tabela de sensibilidade mostra a variacao de TC para q em torno de q*.", body))

# 4. Resultados e validacao
story.append(Paragraph("4. Resultados, validacao com dados reais e interpretacao", h1))
story.append(Paragraph(
    "Dados reais: historico de 30 periodos de vendas de um SKU (data/sales_sample.csv) para estimar D. "
    "Os custos S e H sao informados pelo gestor. O sistema calcula q*, TC* e compara com a politica atual.", body))
tbl = Table(
    [["Parametro", "Valor exemplo"], ["D (demanda)", "1000 unid./periodo"], ["S (custo pedido)", "R$ 50,00/pedido"],
     ["H (custo manut.)", "R$ 2,00/unid./periodo"], ["q* (EOQ)", "223,61 unidades"], ["TC*", "R$ 447,21"]],
    colWidths=[6*cm, 6*cm],
)
tbl.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
]))
story.append(tbl)
story.append(Spacer(1, 8))
story.append(Paragraph(
    "Interpretacao: comprar 223,61 unidades por pedido minimiza o custo total. Desvios de q* aumentam o custo, "
    "mas a curva e relativamente plana proximo ao otimo, indicando robustez moderada.", body))

# 5. Limites e trabalhos futuros
story.append(Paragraph("5. Limites e trabalhos futuros", h1))
for l in [
    "Demanda constante (estender para demanda estocastica).",
    "Custos fixos (incluir desconto por quantidade).",
    "Item unico (estender para multiplos itens com restricao de capital).",
    "Sem ruptura (incluir backorder).",
    "Interface: adicionar autenticacao e multi-usuario.",
]:
    story.append(Paragraph("- " + l, bullet))

story.append(PageBreak())
story.append(Paragraph("Anexo - Arquitetura do sistema", h1))
story.append(Paragraph("Backend: FastAPI + SymPy + SQLite (SQLAlchemy). Endpoints: /api/optimize, /api/epq, /api/fit-demand, /api/scenarios (CRUD), /api/health.", body))
story.append(Paragraph("Frontend: React (Vite) + Recharts. Paginas: Otimizar, Ajustar demanda, Historico, Como a solucao foi escolhida.", body))
story.append(Paragraph("Testes: pytest (derivadas, ponto critico, classificacao, dominio, sensibilidade, bordas, API).", body))

doc.build(story)
print("Gerado:", OUT)
