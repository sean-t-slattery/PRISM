"use client";

import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const API = process.env.NEXT_PUBLIC_API_BASE || "http://127.0.0.1:8000";

function Panel({ title, scope, source, freshness, question, children }: any) {
  return (
    <section className="card">
      <h2 className="text-lg font-semibold mb-1">{title}</h2>
      <div className="meta mb-2">Scope: {scope} | Source: {source} | Freshness: {freshness}</div>
      <div className="meta mb-3">Decision question: {question}</div>
      {children}
    </section>
  );
}

export default function Page() {
  const [overview, setOverview] = useState<any>();
  const [positions, setPositions] = useState<any>();
  const [pnl, setPnl] = useState<any>();
  const [cohorts, setCohorts] = useState<any>();
  const [obs, setObs] = useState<any>();

  useEffect(() => {
    Promise.all([
      fetch(`${API}/api/overview`).then((r) => r.json()),
      fetch(`${API}/api/positions`).then((r) => r.json()),
      fetch(`${API}/api/pnl`).then((r) => r.json()),
      fetch(`${API}/api/cohorts`).then((r) => r.json()),
      fetch(`${API}/api/observability`).then((r) => r.json()),
    ]).then(([a, b, c, d, e]) => {
      setOverview(a);
      setPositions(b);
      setPnl(c);
      setCohorts(d);
      setObs(e);
    });
  }, []);

  if (!overview || !positions || !pnl || !cohorts || !obs) return <main className="p-8">Loading dashboard…</main>;

  const realizedVsUnrealized = [
    { name: "Realized", value: pnl.realized },
    { name: "Unrealized", value: pnl.unrealized },
  ];

  const cohortBars = [
    { name: "Aligned", mean: cohorts.aligned_vs_non_aligned.aligned_avg, n: cohorts.aligned_vs_non_aligned.aligned_n },
    { name: "Non-aligned", mean: cohorts.aligned_vs_non_aligned.non_aligned_avg, n: cohorts.aligned_vs_non_aligned.non_aligned_n },
  ];

  const yesNo = Object.entries(cohorts.yes_vs_no).map(([name, value]) => ({ name, value }));
  const buckets = Object.entries(cohorts.contract_price_buckets).map(([name, count]) => ({ name, count }));
  const marketFamily = Object.entries(cohorts.market_family).map(([name, count]) => ({ name, count }));
  const smallCap = Object.entries(cohorts.small_cap_feasibility).map(([name, value]) => ({ name, value }));
  const triggerStatus = Object.entries(obs.trigger_monitor_status).map(([name, value]) => ({ name, value }));
  const failureModes = Object.entries(obs.failure_mode_attribution).map(([name, count]) => ({ name, count }));
  const queue = ["FIX_HERE", "TRY_ELSEWHERE", "TRY_SOMETHING_NEW"].map((k) => ({ name: k, value: (obs.research_queue[k] || []).length }));
  const spreadCtx = obs.orderbook_enrichment.spread_context;

  return (
    <main className="p-6 space-y-4">
      <h1 className="text-2xl font-bold">PRISM Phase 17 — Live Dashboard & Observability (Paper-only)</h1>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Panel title="Campaign Overview" scope="All campaigns" source={overview.source} freshness={overview.freshness} question={overview.decision_question}>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={overview.campaigns}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="campaign" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="n_experiments" fill="#38bdf8" />
              <Bar dataKey="effective_sample_size_avg" fill="#4ade80" />
            </BarChart>
          </ResponsiveContainer>
        </Panel>

        <Panel title="Current Paper Positions" scope={positions.scope} source={positions.source} freshness={positions.freshness} question={positions.decision_question}>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={positions.positions.slice(0, 30)}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="experiment_id" hide />
              <YAxis domain={[0, 1]} />
              <Tooltip />
              <Legend />
              <Line dataKey="yes_weight" stroke="#22d3ee" dot={false} />
              <Line dataKey="no_weight" stroke="#f43f5e" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </Panel>

        <Panel title="Simulated Near-Real-Time PnL" scope={pnl.scope} source={pnl.source} freshness={pnl.freshness} question={pnl.decision_question}>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={pnl.series}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="t" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line dataKey="cum_pnl" stroke="#4ade80" dot={false} />
              <Line dataKey="price" stroke="#38bdf8" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </Panel>

        <Panel title="Realized vs Unrealized + Historical vs Forward" scope={pnl.scope} source={pnl.source} freshness={pnl.freshness} question="Are gains front-loaded or persistent forward?">
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={realizedVsUnrealized}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" fill="#a78bfa" />
            </BarChart>
          </ResponsiveContainer>
        </Panel>

        <Panel title="Aligned vs Non-aligned Cohorts" scope={cohorts.scope} source={cohorts.source} freshness={cohorts.freshness} question={cohorts.decision_question}>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={cohortBars}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="mean" fill="#22d3ee" />
              <Bar dataKey="n" fill="#4ade80" />
            </BarChart>
          </ResponsiveContainer>
        </Panel>

        <Panel title="YES vs NO Splits" scope={cohorts.scope} source={cohorts.source} freshness={cohorts.freshness} question="Is directionality balanced or one-sided?">
          <ResponsiveContainer width="100%" height={260}>
            <PieChart>
              <Pie data={yesNo} dataKey="value" nameKey="name" outerRadius={90} fill="#38bdf8" label />
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </Panel>

        <Panel title="Contract-Price Bucket Performance" scope={cohorts.scope} source={cohorts.source} freshness={cohorts.freshness} question="Which probability regimes dominate?">
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={buckets}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#f59e0b" />
            </BarChart>
          </ResponsiveContainer>
        </Panel>

        <Panel title="Market-family + Small-cap Feasibility" scope={cohorts.scope} source={cohorts.source} freshness={cohorts.freshness} question="Where are feasible opportunities concentrated?">
          <div className="grid grid-cols-2 gap-2">
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={marketFamily}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#2dd4bf" />
              </BarChart>
            </ResponsiveContainer>
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={smallCap}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#e879f9" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Panel>

        <Panel title="Trigger/Monitor Status + Correction Events" scope={obs.scope} source={obs.source} freshness={obs.freshness} question={obs.decision_question}>
          <div className="grid grid-cols-2 gap-2">
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={triggerStatus}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#f43f5e" />
              </BarChart>
            </ResponsiveContainer>
            <div className="text-sm overflow-auto max-h-56">
              {obs.correction_events.slice(0, 8).map((e: any, i: number) => (
                <div key={i} className="border-b border-slate-700 py-1"><b>{e.experiment_id}</b>: {e.action}</div>
              ))}
            </div>
          </div>
        </Panel>

        <Panel title="Failure-mode Attribution + Research Queue" scope={obs.scope} source={obs.source} freshness={obs.freshness} question="What failure pattern dominates and what should be investigated next?">
          <div className="grid grid-cols-2 gap-2">
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={failureModes}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#fb7185" />
              </BarChart>
            </ResponsiveContainer>
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={queue}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#60a5fa" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Panel>

        <Panel title="Orderbook-enrichment (spread/slippage/liquidity/execution) + Provenance/Freshness" scope={obs.scope} source={obs.source} freshness={obs.freshness} question="Are execution conditions and data provenance adequate for paper deployment?">
          <div className="grid grid-cols-2 gap-2">
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={spreadCtx}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="bucket" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#34d399" />
              </BarChart>
            </ResponsiveContainer>
            <div className="text-sm">
              <div>Slippage estimate (bps proxy): <b>{obs.orderbook_enrichment.slippage_estimate_bps.toFixed(2)}</b></div>
              <div>Liquidity pass/fail: <b>{obs.orderbook_enrichment.liquidity_filters.passes}</b> / <b>{obs.orderbook_enrichment.liquidity_filters.fails}</b></div>
              <div>Execution feasible/non-feasible: <b>{obs.orderbook_enrichment.execution_feasibility.feasible}</b> / <b>{obs.orderbook_enrichment.execution_feasibility.not_feasible}</b></div>
              <div className="mt-2">Provenance: repo={obs.provenance.repo}, paper_only={String(obs.provenance.paper_only)}, live_trading={String(obs.provenance.live_trading)}</div>
              <div className="meta mt-2">Generated from canonical campaign analysis tables and summaries.</div>
            </div>
          </div>
        </Panel>
      </div>
    </main>
  );
}
