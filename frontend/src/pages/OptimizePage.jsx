import React, { useState } from "react";
import axios from "axios";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ReferenceDot, ResponsiveContainer } from "recharts";

const API = "/api";

export default function OptimizePage({ onSaved }) {
  const [D, setD] = useState(1000);
  const [S, setS] = useState(50);
  const [H, setH] = useState(2);
  const [qAtual, setQAtual] = useState("");
  const [name, setName] = useState("Cenario 1");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const optimize = async () => {
    setError("");
    try {
      const r = await axios.post(`${API}/optimize`, { D: +D, S: +S, H: +H, eps: 0.05, q_atual: qAtual ? +qAtual : null });
      setResult(r.data);
    } catch (e) {
      setError(e.response?.data?.detail || e.message);
    }
  };

  const save = async () => {
    if (!result) return;
    setSaving(true);
    try {
      await axios.post(`${API}/scenarios`, { name, D: +D, S: +S, H: +H });
      onSaved && onSaved();
    } catch (e) {
      setError(e.response?.data?.detail || e.message);
    } finally {
      setSaving(false);
    }
  };

  // build chart data around q*
  const chartData = result
    ? Array.from({ length: 41 }, (_, i) => {
        const factor = 0.4 + i * 0.04; // 0.4..2.0
        const q = result.q_star * factor;
        const tc = (D / q) * S + (q / 2) * H;
        return { q: +q.toFixed(2), tc: +tc.toFixed(2) };
      })
    : [];

  return (
    <div>
      <div className="card">
        <h3>Parametros do modelo EOQ</h3>
        <div className="row">
          <div className="field">
            <label>Demanda D (unid./periodo)</label>
            <input type="number" value={D} onChange={(e) => setD(e.target.value)} />
          </div>
          <div className="field">
            <label>Custo de pedido S (R$/pedido)</label>
            <input type="number" value={S} onChange={(e) => setS(e.target.value)} />
          </div>
          <div className="field">
            <label>Custo de manutencao H (R$/unid./periodo)</label>
            <input type="number" value={H} onChange={(e) => setH(e.target.value)} />
          </div>
          <div className="field">
            <label>Quantidade atual praticada (opcional)</label>
            <input type="number" value={qAtual} onChange={(e) => setQAtual(e.target.value)} placeholder="ex.: 200" />
          </div>
        </div>
        <div style={{ marginTop: 12 }}>
          <button className="btn" onClick={optimize}>Calcular otimo</button>
        </div>
        {error && <div className="error">{error}</div>}
      </div>

      {result && (
        <>
          <div className="card result">
            <h3>Resultado</h3>
            <div>
              <span className="kpi"><span className="label">q* (quantidade otima)</span><br /><span className="value">{result.q_star}</span></span>
              <span className="kpi"><span className="label">TC* (custo minimo)</span><br /><span className="value">R$ {result.tc_star}</span></span>
              <span className="kpi"><span className="label">Classificacao</span><br /><span className="value" style={{ fontSize: 14 }}>{result.classification}</span></span>
            </div>
            <p style={{ marginTop: 12, fontSize: 13 }}>
              <strong>Formula:</strong> {result.formula_q} ; {result.formula_tc}
            </p>
            <p style={{ fontSize: 13 }}><strong>Dominio:</strong> {result.domain}</p>
          </div>

          <div className="card">
            <h3>Gráfico TC(q)</h3>
            <div className="chart-wrap">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="q" label={{ value: "q", position: "insideBottom", offset: -5 }} />
                  <YAxis label={{ value: "TC", angle: -90, position: "insideLeft" }} />
                  <Tooltip />
                  <Line type="monotone" dataKey="tc" stroke="#1e3a8a" dot={false} />
                  <ReferenceDot x={result.q_star} y={result.tc_star} r={6} fill="#dc2626" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card">
            <h3>Passos (derivadas)</h3>
            <ol className="steps">
              {result.steps.map((s, i) => <li key={i}>{s}</li>)}
            </ol>
            <p style={{ fontSize: 13, marginTop: 8 }}>
              <strong>TC'(q):</strong> <span className="mono">{result.derivative_first}</span><br />
              <strong>TC''(q):</strong> <span className="mono">{result.derivative_second}</span><br />
              <strong>Ponto critico:</strong> <span className="mono">{result.critical_point}</span>
            </p>
          </div>

          {result.ganho && (
            <div className="card result">
              <h3>Comparacao com politica atual</h3>
              <table>
                <tbody>
                  <tr><td>Quantidade atual</td><td>{result.ganho.q_atual}</td></tr>
                  <tr><td>Custo atual (TC)</td><td>R$ {result.ganho.tc_atual}</td></tr>
                  <tr><td>Custo otimo (TC*)</td><td>R$ {result.tc_star}</td></tr>
                  <tr><td>Ganho absoluto</td><td>R$ {result.ganho.ganho_abs}</td></tr>
                  <tr><td>Ganho percentual</td><td>{result.ganho.ganho_pct}%</td></tr>
                </tbody>
              </table>
            </div>
          )}

          <div className="card">
            <h3>Analise de fronteira</h3>
            <table>
              <thead><tr><th>Limite</th><th>TC</th><th>Motivo</th></tr></thead>
              <tbody>
                {result.fronteira.map((f, i) => (
                  <tr key={i}><td>{f.limite}</td><td>{f.TC}</td><td>{f.motivo}</td></tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="card">
            <h3>Sensibilidade</h3>
            <table>
              <thead>
                <tr><th>q</th><th>fator</th><th>TC</th><th>delta TC %</th></tr>
              </thead>
              <tbody>
                {result.sensitivity.map((s, i) => (
                  <tr key={i}>
                    <td>{s.q}</td>
                    <td>{s.factor}</td>
                    <td>{s.tc}</td>
                    <td>{s.delta_tc_pct}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="card">
            <h3>Salvar cenario</h3>
            <div className="row">
              <div className="field">
                <label>Nome</label>
                <input value={name} onChange={(e) => setName(e.target.value)} />
              </div>
            </div>
            <div style={{ marginTop: 12 }}>
              <button className="btn" onClick={save} disabled={saving}>{saving ? "Salvando..." : "Salvar"}</button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
