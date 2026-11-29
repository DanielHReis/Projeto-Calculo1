import React from "react";

export default function HowPage() {
  return (
    <div className="card">
      <h3>Como a solucao foi escolhida</h3>
      <p style={{ fontSize: 14 }}>
        O problema e minimizar o custo total anual de estoque para um unico item,
        com demanda constante. O custo total e a soma do custo de pedido e do custo de manutencao.
      </p>

      <h4>1. Funcao objetivo</h4>
      <p className="mono">TC(q) = (D/q) * S + (q/2) * H ,  q &gt; 0</p>
      <ul className="bullets">
        <li><strong>D</strong>: demanda (unidades/periodo)</li>
        <li><strong>S</strong>: custo de pedido (R$/pedido)</li>
        <li><strong>H</strong>: custo de manutencao (R$/unidade/periodo)</li>
        <li><strong>q</strong>: quantidade por pedido (variavel de decisao)</li>
      </ul>

      <h4>2. Primeira derivada (ponto critico)</h4>
      <p className="mono">TC'(q) = - D*S / q^2 + H/2</p>
      <p className="mono">TC'(q) = 0  =&gt;  q* = sqrt(2*D*S / H)</p>

      <h4>3. Segunda derivada (classificacao)</h4>
      <p className="mono">TC''(q) = 2*D*S / q^3</p>
      <p>Como D, S, q &gt; 0, temos TC''(q) &gt; 0, portanto o ponto critico e um <strong>minimo</strong> (global, por convexidade).</p>

      <h4>4. Custo minimo</h4>
      <p className="mono">TC* = sqrt(2 * D * S * H)</p>

      <h4>5. Sensibilidade</h4>
      <p style={{ fontSize: 14 }}>
        A tabela de sensibilidade na aba "Otimizar" mostra como o custo total varia quando q se afasta de q*.
        Pequenos desvios de q* aumentam pouco o custo (curva plana no fundo), mas desvios grandes (ex.: metade ou o dobro)
        elevam significativamente o custo total. Isso justifica a importancia de calcular q* com dados reais.
      </p>

      <h4>6. Validacao com dados reais</h4>
      <p style={{ fontSize: 14 }}>
        A demanda D e estimada a partir de historico de vendas (aba "Ajustar demanda"), e S, H sao informados pelo gestor.
        O sistema compara o custo no q* com o custo da politica atual de compra, demonstrando o ganho.
      </p>

      <h4>Referencias cientificas</h4>
      <ul className="bullets">
        <li>Erlenkotter, D. (1990). Ford Whitman Harris and the Economic Order Quantity Model. Operations Research, 38(6), 937-946. DOI: 10.1287/opre.38.6.937</li>
        <li>Andriolo, A. et al. (2014). A century of evolution from Harris's basic lot size model. IJPE, 155, 16-38. DOI: 10.1016/j.ijpe.2014.01.013</li>
        <li>Harris, F. W. (1913). How many parts to make at once. Factory.</li>
        <li>Wilson, R. H. (1934). A scientific routine for stock control. Harvard Business Review, 13(1), 116-128.</li>
        <li>Silver, E. A., Pyke, D. F. & Thomas, D. J. (2016). Inventory and Production Management in Supply Chains. CRC Press.</li>
      </ul>
    </div>
  );
}
