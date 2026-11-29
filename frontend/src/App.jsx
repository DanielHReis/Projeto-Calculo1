import React, { useState } from "react";
import OptimizePage from "./pages/OptimizePage.jsx";
import FitPage from "./pages/FitPage.jsx";
import HistoryPage from "./pages/HistoryPage.jsx";
import HowPage from "./pages/HowPage.jsx";

const TABS = [
  { id: "optimize", label: "Otimizar" },
  { id: "fit", label: "Ajustar demanda" },
  { id: "history", label: "Historico" },
  { id: "how", label: "Como a solucao foi escolhida" },
];

export default function App() {
  const [tab, setTab] = useState("optimize");
  const [refresh, setRefresh] = useState(0);
  return (
    <div className="app">
      <header className="header">
        <h1>EOQ - Lote Economico de Pedido</h1>
        <p>Minimizacao do custo total de estoque (pedido + manutencao)</p>
      </header>
      <nav className="tabs">
        {TABS.map((t) => (
          <button
            key={t.id}
            className={tab === t.id ? "tab active" : "tab"}
            onClick={() => setTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </nav>
      <main className="main">
        {tab === "optimize" && <OptimizePage onSaved={() => setRefresh((r) => r + 1)} />}
        {tab === "fit" && <FitPage />}
        {tab === "history" && <HistoryPage refresh={refresh} />}
        {tab === "how" && <HowPage />}
      </main>
      <footer className="footer">
        Disciplina: Res. Diferencial de Problemas - Prof. Pedro Girotto
      </footer>
    </div>
  );
}
