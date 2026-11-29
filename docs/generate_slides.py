from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
import os

OUT = os.path.join(os.path.dirname(__file__), "apresentacao.pptx")
prs = Presentation()

def add_title_slide(title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = title
    slide.placeholders[1].text = subtitle

def add_bullet_slide(title, bullets):
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = title
    tf = slide.placeholders[1].text_frame
    tf.text = bullets[0]
    for b in bullets[1:]:
        p = tf.add_paragraph()
        p.text = b
        p.level = 0

add_title_slide("EOQ - Lote Economico de Pedido", "Minimizacao do custo total de estoque\nDisciplina: Res. Diferencial de Problemas\nProf. Pedro Girotto")

add_bullet_slide("Problema real", [
    "Minimizar custo total anual de estoque de um item com demanda constante.",
    "Custo total = custo de pedido + custo de manutencao.",
    "Persona: Carlos, gerente de compras de farmacia de bairro.",
])

add_bullet_slide("Modelagem matematica", [
    "Variavel de decisao: q (quantidade por pedido), q > 0.",
    "Parametros: D (demanda), S (custo de pedido), H (custo de manutencao).",
    "Funcao objetivo: TC(q) = (D/q)*S + (q/2)*H.",
])

add_bullet_slide("Derivadas e classificacao", [
    "TC'(q) = -D*S/q^2 + H/2.",
    "Ponto critico: q* = sqrt(2*D*S/H).",
    "TC''(q) = 2*D*S/q^3 > 0 -> minimo (global).",
    "Custo minimo: TC* = sqrt(2*D*S*H).",
])

add_bullet_slide("Validacao com dados reais", [
    "Historico de 30 periodos de vendas (data/sales_sample.csv).",
    "Estimativa de D pela media das vendas.",
    "S e H informados pelo gestor.",
    "Comparacao do custo no q* com a politica atual.",
])

add_bullet_slide("Arquitetura do sistema", [
    "Backend: FastAPI + SymPy + SQLite (SQLAlchemy).",
    "Frontend: React (Vite) + Recharts.",
    "Endpoints: /api/optimize, /api/fit-demand, /api/scenarios (CRUD), /api/health.",
    "Secao 'Como a solucao foi escolhida' com justificativa matematica.",
])

add_bullet_slide("Demonstracao", [
    "Aba 'Otimizar': informar D, S, H (e q atual opcional) -> calcular q* e TC*.",
    "Grafico TC(q) com ponto otimo destacado.",
    "Comparacao com politica atual (ganho).",
    "Analise de fronteira.",
    "Tabela de sensibilidade.",
    "Aba 'Ajustar demanda': upload de CSV.",
    "Aba 'Historico': cenarios salvos e export CSV.",
])

add_bullet_slide("Testes", [
    "pytest: derivadas, ponto critico, classificacao, dominio, sensibilidade.",
    "Casos de borda (D, S, H <= 0).",
    "Testes de API (health, optimize, CRUD, fit-demand).",
])

add_bullet_slide("Referencias cientificas", [
    "Erlenkotter (1990), Operations Research.",
    "Andriolo et al. (2014), IJPE.",
    "Harris (1913), Factory.",
    "Wilson (1934), Harvard Business Review.",
    "Silver, Pyke & Thomas (2016), CRC Press.",
])

add_bullet_slide("Limites e trabalhos futuros", [
    "Demanda constante -> estocastica.",
    "Custos fixos -> desconto por quantidade.",
    "Item unico -> multiplos itens.",
    "Sem ruptura -> backorder.",
])

prs.save(OUT)
print("Gerado:", OUT)
