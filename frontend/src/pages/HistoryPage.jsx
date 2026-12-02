import React, { useCallback, useEffect, useState } from "react";
import axios from "axios";

const API = "/api";

export default function HistoryPage({ refresh }) {
  const [items, setItems] = useState([]);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      const r = await axios.get(`${API}/scenarios`);
      setItems(r.data);
      setError("");
    } catch (e) {
      setError(e.response?.data?.detail || e.message);
    }
  }, []);

  useEffect(() => { load(); }, [load, refresh]);

  const remove = async (id) => {
    try {
      await axios.delete(`${API}/scenarios/${id}`);
      load();
    } catch (e) {
      setError(e.response?.data?.detail || e.message);
    }
  };

  return (
    <div>
      <div className="card">
        <h3>Cenarios salvos</h3>
        {error && <div className="error">{error}</div>}
        {items.length === 0 && <p style={{ fontSize: 13 }}>Nenhum cenario salvo.</p>}
        {items.length > 0 && (
          <table>
            <thead>
              <tr><th>ID</th><th>Nome</th><th>D</th><th>S</th><th>H</th><th>q*</th><th>TC*</th><th>Criado em</th><th>Acoes</th></tr>
            </thead>
            <tbody>
              {items.map((it) => (
                <tr key={it.id}>
                  <td>{it.id}</td>
                  <td>{it.name}</td>
                  <td>{it.D}</td>
                  <td>{it.S}</td>
                  <td>{it.H}</td>
                  <td>{it.result?.q_star}</td>
                  <td>{it.result?.tc_star}</td>
                  <td>{new Date(it.created_at).toLocaleString()}</td>
                  <td>
                    <a href={`/api/scenarios/${it.id}/export`} className="btn" style={{ marginRight: 6, textDecoration: "none", display: "inline-block" }}>Exportar</a>
                    <button className="btn danger" onClick={() => remove(it.id)}>Excluir</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
