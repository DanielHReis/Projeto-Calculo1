import React, { useState } from "react";
import axios from "axios";

const API = "/api";

export default function FitPage() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const upload = async () => {
    if (!file) return;
    setError("");
    setLoading(true);
    const fd = new FormData();
    fd.append("file", file);
    try {
      const r = await axios.post(`${API}/fit-demand`, fd, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResult(r.data);
    } catch (e) {
      setError(e.response?.data?.detail || e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="card">
        <h3>Ajustar demanda a partir de dados reais (CSV)</h3>
        <p style={{ fontSize: 13, color: "#6b7280" }}>
          Envie um CSV com coluna <code>quantity</code> (ou demanda/q). O sistema estima a demanda media D.
        </p>
        <input type="file" accept=".csv" onChange={(e) => setFile(e.target.files[0])} />
        <div style={{ marginTop: 12 }}>
          <button className="btn" onClick={upload} disabled={loading || !file}>
            {loading ? "Processando..." : "Enviar"}
          </button>
        </div>
        {error && <div className="error">{error}</div>}
      </div>

      {result && (
        <div className="card result">
          <h3>Estimativa de demanda</h3>
          <table>
            <tbody>
              <tr><td>Observacoes (n)</td><td>{result.n}</td></tr>
              <tr><td>D media (usar como D)</td><td>{result.D_mean.toFixed(2)}</td></tr>
              <tr><td>D mediana</td><td>{result.D_median.toFixed(2)}</td></tr>
              <tr><td>Desvio padrao</td><td>{result.D_std.toFixed(2)}</td></tr>
              <tr><td>D min</td><td>{result.D_min}</td></tr>
              <tr><td>D max</td><td>{result.D_max}</td></tr>
              <tr><td>Registros inseridos no BD</td><td>{result.inserted}</td></tr>
            </tbody>
          </table>
          <p style={{ fontSize: 13, marginTop: 12 }}>
            Use <strong>D media</strong> como parametro de demanda na aba "Otimizar".
          </p>
        </div>
      )}
    </div>
  );
}
