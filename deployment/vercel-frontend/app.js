(() => {
  const metaApiBase = document.querySelector('meta[name="prism-api-base"]')?.getAttribute('content')?.trim();
  const globalApiBase = (typeof window !== 'undefined' && typeof window.__API_BASE__ === 'string')
    ? window.__API_BASE__.trim()
    : '';
  const API_BASE = globalApiBase || metaApiBase || localStorage.getItem('PRISM_API_BASE') || 'http://localhost:8000';

  const state = {
    markets: [],
    selectedMarket: null,
    selectedRange: 'day',
    strategyRegistry: [],
    strategySummaries: [],
    selectedStrategy: null,
    cumulativePnl: [],
    cumulativePnlAll: [],
    strategyPnlMatrix: [],
    strategyPnlSort: 'pnl_desc',
    strategyPnlProfitableOnly: false,
    marketTrades: [],
    playback: [],
    leakage: [],
    orderbook: [],
  };

  const chartMeta = {
    pnl: null,
    playback: null,
  };

  const el = (id) => document.getElementById(id);
  const setText = (id, text) => {
    const node = el(id);
    if (node) node.textContent = text;
  };
  const setClass = (id, className) => {
    const node = el(id);
    if (node) node.className = className;
  };

  const toNum = (v, fallback = 0) => {
    const n = Number(v);
    return Number.isFinite(n) ? n : fallback;
  };

  const formatMoney = (v, digits = 2) => {
    const n = toNum(v, 0);
    const sign = n < 0 ? '-' : '';
    return `${sign}$${Math.abs(n).toFixed(digits)}`;
  };

  async function api(path) {
    const r = await fetch(`${API_BASE}${path}`);
    if (!r.ok) throw new Error(`${path} -> ${r.status}`);
    const payload = await r.json();
    if (payload.ok === false) throw new Error(payload.error?.message || 'API error');
    return payload.data ?? payload;
  }

  function drawLineChart(canvas, points, yAccessor, options = {}) {
    const ctx = canvas.getContext('2d');
    const W = canvas.width;
    const H = canvas.height;
    const pad = { l: 56, r: 20, t: 20, b: 35 };

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#0f141b';
    ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = '#30363d';
    ctx.beginPath();
    ctx.moveTo(pad.l, pad.t);
    ctx.lineTo(pad.l, H - pad.b);
    ctx.lineTo(W - pad.r, H - pad.b);
    ctx.stroke();

    if (!points || !points.length) {
      ctx.fillStyle = '#8b949e';
      ctx.font = '12px sans-serif';
      ctx.fillText('No data in selected range', 20, 24);
      return null;
    }

    const chartPoints = points
      .map((d, i) => ({ d, i, xTs: new Date(d.timestamp).getTime(), yVal: toNum(yAccessor(d), NaN) }))
      .filter((p) => Number.isFinite(p.xTs) && Number.isFinite(p.yVal))
      .sort((a, b) => a.xTs - b.xTs);

    if (!chartPoints.length) {
      ctx.fillStyle = '#8b949e';
      ctx.font = '12px sans-serif';
      ctx.fillText('No plottable numeric points', 20, 24);
      return null;
    }

    let minX = Math.min(...chartPoints.map((p) => p.xTs));
    let maxX = Math.max(...chartPoints.map((p) => p.xTs));
    let minY = Math.min(...chartPoints.map((p) => p.yVal));
    let maxY = Math.max(...chartPoints.map((p) => p.yVal));

    if (options.forceIncludeZeroY) {
      minY = Math.min(minY, 0);
      maxY = Math.max(maxY, 0);
    }

    if (minY === maxY) {
      const span = Math.abs(minY || 1) * 0.05 || 0.01;
      minY -= span;
      maxY += span;
    }

    const x = (v) => pad.l + ((v - minX) / ((maxX - minX) || 1)) * (W - pad.l - pad.r);
    const y = (v) => H - pad.b - ((v - minY) / ((maxY - minY) || 1)) * (H - pad.t - pad.b);

    const drawYTicks = options.drawYTicks !== false;
    if (drawYTicks) {
      const ticks = 4;
      ctx.font = '11px sans-serif';
      for (let i = 0; i <= ticks; i += 1) {
        const t = i / ticks;
        const yVal = maxY - (maxY - minY) * t;
        const py = pad.t + (H - pad.t - pad.b) * t;
        ctx.strokeStyle = 'rgba(139,148,158,0.18)';
        ctx.beginPath();
        ctx.moveTo(pad.l, py);
        ctx.lineTo(W - pad.r, py);
        ctx.stroke();

        ctx.fillStyle = '#8b949e';
        const label = options.yFormatter ? options.yFormatter(yVal) : yVal.toFixed(3);
        ctx.fillText(label, 6, py + 4);
      }
    }

    if (minY < 0 && maxY > 0) {
      const y0 = y(0);
      ctx.strokeStyle = 'rgba(248,81,73,0.6)';
      ctx.setLineDash([5, 4]);
      ctx.beginPath();
      ctx.moveTo(pad.l, y0);
      ctx.lineTo(W - pad.r, y0);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    (options.leakage || []).forEach((w) => {
      if (!w.start_time || !w.end_time) return;
      const x1 = x(new Date(w.start_time).getTime());
      const x2 = x(new Date(w.end_time).getTime());
      ctx.fillStyle = 'rgba(210, 153, 34, 0.22)';
      ctx.fillRect(Math.min(x1, x2), pad.t, Math.abs(x2 - x1), H - pad.t - pad.b);
    });

    const screenPoints = chartPoints.map((p) => ({
      ...p,
      px: x(p.xTs),
      py: y(p.yVal),
    }));

    ctx.strokeStyle = options.lineColor || '#58a6ff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    screenPoints.forEach((p, i) => {
      if (i === 0) ctx.moveTo(p.px, p.py); else ctx.lineTo(p.px, p.py);
    });
    ctx.stroke();

    (options.trades || []).forEach((t) => {
      const tTs = new Date(t.timestamp).getTime();
      if (!Number.isFinite(tTs)) return;
      const px = x(tTs);
      const py = y(toNum(options.tradePriceAccessor ? options.tradePriceAccessor(t) : chartPoints[chartPoints.length - 1].yVal, chartPoints[chartPoints.length - 1].yVal));
      const buy = String(t.action).toUpperCase() === 'BUY';
      const yes = String(t.contract_side).toUpperCase() === 'YES';
      ctx.fillStyle = buy ? '#3fb950' : '#f85149';
      ctx.beginPath();
      ctx.arc(px, py, 4, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#0d1117';
      ctx.lineWidth = 1;
      ctx.stroke();
      ctx.fillStyle = yes ? '#9be9a8' : '#ffb3b3';
      ctx.font = '10px sans-serif';
      ctx.fillText(`${t.action}/${t.contract_side}`, px + 6, py - 6);
    });

    ctx.fillStyle = '#8b949e';
    ctx.font = '11px sans-serif';
    ctx.fillText(options.yLabel || '', 6, 12);
    ctx.fillText(options.xLabel || 'time', W - 80, H - 8);

    return {
      pad,
      minX,
      maxX,
      minY,
      maxY,
      points: screenPoints,
      toCanvasX: x,
      toCanvasY: y,
    };
  }

  function nearestChartPoint(meta, mouseX) {
    if (!meta || !meta.points || !meta.points.length) return null;
    let lo = 0;
    let hi = meta.points.length - 1;
    while (lo < hi) {
      const mid = Math.floor((lo + hi) / 2);
      if (meta.points[mid].px < mouseX) lo = mid + 1;
      else hi = mid;
    }
    const idx = lo;
    const cand = [meta.points[idx - 1], meta.points[idx], meta.points[idx + 1]].filter(Boolean);
    cand.sort((a, b) => Math.abs(a.px - mouseX) - Math.abs(b.px - mouseX));
    return cand[0] || null;
  }

  function wireHover(canvasId, metaKey, onPoint) {
    const canvas = el(canvasId);
    if (!canvas) return;

    canvas.onmousemove = (ev) => {
      const meta = chartMeta[metaKey];
      if (!meta) return;
      const rect = canvas.getBoundingClientRect();
      const x = (ev.clientX - rect.left) * (canvas.width / rect.width);
      const p = nearestChartPoint(meta, x);
      if (p) onPoint(p);
    };
  }

  function renderStrategySelector() {
    const select = el('strategySelect');
    select.innerHTML = '';
    state.strategyRegistry.forEach((row, idx) => {
      const strategyId = row.strategy_spec_id || row.strategy_id;
      const opt = document.createElement('option');
      opt.value = strategyId;
      opt.textContent = `${strategyId} · ${row.placement_eligibility || 'UNKNOWN'}`;
      if (!state.selectedStrategy && idx === 0) state.selectedStrategy = strategyId;
      select.appendChild(opt);
    });
    select.value = state.selectedStrategy || '';
    select.onchange = async () => {
      state.selectedStrategy = select.value;
      renderStrategyOverview();
      await refreshPnlData();
      renderStrategyPnlTable();
      renderPortfolioDiagnostics();
      renderPnlChart();
      await refreshMarketPanels();
    };
  }

  function renderStrategyOverview() {
    const row = state.strategyRegistry.find((r) => (r.strategy_spec_id || r.strategy_id) === state.selectedStrategy) || state.strategyRegistry[0];
    const summary = state.strategySummaries.find((s) => s.strategy_id === (row?.strategy_spec_id || row?.strategy_id));
    setText('strategySummary', row ? `${row.strategy_spec_id || row.strategy_id} (${row.placement_eligibility || 'UNKNOWN'})` : 'No strategy loaded');
    setText('laymanExplanation', summary?.layman_description || 'Layman summary unavailable');
    setText('strategyContexts', row ? `Allowed market contexts: ${row.allowed_market_event_context || 'not provided'}` : '');
    setText('overviewSource', 'Source: /api/strategy-registry + /api/strategy-summaries');
    setText('overviewFreshness', `Freshness: ${new Date().toISOString()}`);
    setText('overviewScope', 'Scope: operable strategies only');
  }

  function renderMarketList() {
    const ul = el('marketList');
    const select = el('marketSelect');
    ul.innerHTML = '';
    select.innerHTML = '';

    state.markets.forEach((m, idx) => {
      const depth = m.full_depth_available ? 'full' : 'gap';
      const li = document.createElement('li');
      li.textContent = `${m.market_id} · ${m.status} · depth:${depth}`;
      li.className = state.selectedMarket === m.market_id ? 'active' : '';
      li.onclick = async () => {
        state.selectedMarket = m.market_id;
        select.value = m.market_id;
        await refreshMarketPanels();
      };
      ul.appendChild(li);

      const opt = document.createElement('option');
      opt.value = m.market_id;
      opt.textContent = m.market_id;
      if (!state.selectedMarket && idx === 0) state.selectedMarket = m.market_id;
      select.appendChild(opt);
    });

    select.value = state.selectedMarket || '';
    select.onchange = async () => {
      state.selectedMarket = select.value;
      await refreshMarketPanels();
    };

    setText('marketSource', 'Source: /api/markets');
    setText('marketFreshness', `Freshness: ${new Date().toISOString()}`);
    setText('marketScope', 'Scope: resolved markets under test');
  }

  function buildStrategyMatrixFallback() {
    const grouped = {};
    (state.cumulativePnlAll || []).forEach((r) => {
      grouped[r.strategy_id] = grouped[r.strategy_id] || { count: 0, pnl: 0, wins: 0, lastTs: null };
      grouped[r.strategy_id].count += 1;
      grouped[r.strategy_id].pnl = Number(r.cumulative_pnl || grouped[r.strategy_id].pnl || 0);
      grouped[r.strategy_id].lastTs = r.timestamp || grouped[r.strategy_id].lastTs;
      if (Number(r.realized_pnl || 0) > 0) grouped[r.strategy_id].wins += 1;
    });

    const ids = [...new Set((state.strategyRegistry || []).map((r) => (r.strategy_spec_id || r.strategy_id)).filter(Boolean))];
    const generatedAt = new Date().toISOString();
    return ids.map((sid) => {
      const g = grouped[sid] || { count: 0, pnl: 0, wins: 0, lastTs: null };
      const winRate = g.count ? ((g.wins / g.count) * 100) : 0;
      return {
        strategy_id: sid,
        count: g.count,
        has_canonical_trades: g.count > 0,
        status: g.count > 0 ? 'HAS_DATA' : 'NO_DATA_IN_CURRENT_CANONICAL_WINDOW',
        last_timestamp: g.lastTs,
        realized_pnl_sum: 0,
        last_cumulative_pnl: Number(g.pnl || 0),
        win_rate_pct: winRate,
        generated_at: generatedAt,
      };
    });
  }

  async function refreshPnlData() {
    const pnlAll = await api('/api/pnl/cumulative?range=full');
    state.cumulativePnlAll = pnlAll.items || pnlAll || [];

    try {
      const matrix = await api('/api/pnl/strategy-matrix');
      state.strategyPnlMatrix = matrix.items || matrix || [];
    } catch (_) {
      state.strategyPnlMatrix = buildStrategyMatrixFallback();
    }

    const strategyQuery = state.selectedStrategy ? `strategy_id=${encodeURIComponent(state.selectedStrategy)}&` : '';
    const pnlSelected = await api(`/api/pnl/cumulative?${strategyQuery}range=full`);
    state.cumulativePnl = pnlSelected.items || pnlSelected || [];
  }

  function renderStrategyPnlTable() {
    const body = el('strategyPnlBody');
    body.innerHTML = '';

    let rows = (state.strategyPnlMatrix || []).map((r) => ({
      sid: r.strategy_id,
      trades: Number(r.count || 0),
      pnl: Number(r.last_cumulative_pnl || 0),
      winRate: Number(r.win_rate_pct || 0),
      status: r.status || 'UNKNOWN',
      lastTs: r.last_timestamp || null,
    }));

    if (state.strategyPnlProfitableOnly) {
      rows = rows.filter((r) => r.pnl > 0);
    }

    const sortKey = state.strategyPnlSort;
    rows.sort((a, b) => {
      switch (sortKey) {
        case 'pnl_asc': return a.pnl - b.pnl;
        case 'win_desc': return b.winRate - a.winRate;
        case 'trades_desc': return b.trades - a.trades;
        case 'name_asc': return String(a.sid).localeCompare(String(b.sid));
        case 'pnl_desc':
        default:
          return b.pnl - a.pnl;
      }
    });

    if (!rows.length) {
      const tr = document.createElement('tr');
      tr.innerHTML = `<td colspan="5">No strategies match the current filter.</td>`;
      body.appendChild(tr);
    } else {
      rows.forEach((r) => {
        const tr = document.createElement('tr');
        tr.innerHTML = `<td title="Last update: ${r.lastTs || 'n/a'}">${r.sid}</td><td>${r.trades}</td><td>${formatMoney(r.pnl, 4)}</td><td>${r.winRate.toFixed(1)}%</td><td>${r.status}</td>`;
        body.appendChild(tr);
      });
    }

    const generatedAt = (state.strategyPnlMatrix[0] && state.strategyPnlMatrix[0].generated_at) || new Date().toISOString();
    setText('strategyPnlSource', 'Source: /api/pnl/strategy-matrix');
    setText('strategyPnlFreshness', `Freshness: ${generatedAt}`);
    setText('strategyPnlScope', `Scope: all operable strategies (sorted: ${state.strategyPnlSort})`);
  }

  function renderPortfolioDiagnostics() {
    const matrixRows = state.strategyPnlMatrix || [];
    const totalEvents = matrixRows.reduce((acc, r) => acc + toNum(r.count, 0), 0);
    const closeTrades = Math.floor(totalEvents / 2);

    const realized = (state.cumulativePnlAll || []).map((r) => toNum(r.realized_pnl_usd ?? r.realized_pnl, 0));
    const wins = realized.filter((x) => x > 0).length;
    const losses = realized.filter((x) => x < 0).length;
    const net = realized.reduce((a, b) => a + b, 0);

    const capitalBase = toNum(matrixRows[0]?.capital_base_usd, 300);
    const roiPct = capitalBase > 0 ? (net / capitalBase) * 100.0 : 0;
    const winRate = closeTrades > 0 ? (wins / closeTrades) * 100.0 : 0;

    setText('diagClosedTrades', `${closeTrades}`);
    setText('diagWinsLosses', `${wins} / ${losses}`);
    setText('diagWinRate', `${winRate.toFixed(2)}%`);
    setText('diagNetPnl', formatMoney(net, 4));
    setText('diagRoi', `${roiPct.toFixed(4)}%`);
    setClass('diagNetPnl', `lead ${net >= 0 ? 'positive' : 'negative'}`);
    setClass('diagRoi', `lead ${roiPct >= 0 ? 'positive' : 'negative'}`);

    setText('diagRoiDenominator', `ROI denominator: shared capital base = ${formatMoney(capitalBase, 2)} (user-specified fixed base).`);
    setText('diagSource', 'Source: /api/pnl/cumulative + /api/pnl/strategy-matrix');
    setText('diagFreshness', `Freshness: ${new Date().toISOString()}`);
    setText('diagScope', 'Scope: all strategies in active canonical window');
  }

  function renderOrderbookPanel() {
    const body = el('orderbookBody');
    body.innerHTML = '';
    const rows = state.orderbook || [];
    rows.slice(0, 8).forEach((r) => {
      const tr = document.createElement('tr');
      tr.innerHTML = `<td>${r.snapshot_time || '—'}</td><td>${r.depth_type || '—'}</td><td>${r.best_bid ?? '—'}</td><td>${r.best_ask ?? '—'}</td>`;
      body.appendChild(tr);
    });
    const fullDepth = rows.some((r) => r.depth_type === 'FULL_DEPTH_ARCHIVE');
    const bestOnly = rows.some((r) => r.depth_type === 'BEST_QUOTE_ONLY');
    setText('orderbookSummary', `Coverage for ${state.selectedMarket}: ${fullDepth ? 'full-depth available' : (bestOnly ? 'best-quote only / full-depth gap' : 'no orderbook rows')}. Rows loaded: ${rows.length}.`);
    setText('orderbookSource', `Source: /api/market/${state.selectedMarket}/orderbook`);
    setText('orderbookFreshness', `Freshness: ${new Date().toISOString()}`);
    setText('orderbookScope', `Scope: ${state.selectedRange}`);
  }

  function nearestPlaybackPriceByTimestamp(tsMs) {
    const points = (chartMeta.playback && chartMeta.playback.points) || [];
    if (!points.length || !Number.isFinite(tsMs)) return 0.5;
    let lo = 0;
    let hi = points.length - 1;
    while (lo < hi) {
      const mid = Math.floor((lo + hi) / 2);
      if (points[mid].xTs < tsMs) lo = mid + 1;
      else hi = mid;
    }
    const idx = lo;
    const cands = [points[idx - 1], points[idx], points[idx + 1]].filter(Boolean);
    cands.sort((a, b) => Math.abs(a.xTs - tsMs) - Math.abs(b.xTs - tsMs));
    return cands[0] ? cands[0].yVal : 0.5;
  }

  async function refreshMarketPanels() {
    if (!state.selectedMarket) return;
    state.playback = await api(`/api/market/${encodeURIComponent(state.selectedMarket)}/playback?range=${state.selectedRange}`);
    state.orderbook = await api(`/api/market/${encodeURIComponent(state.selectedMarket)}/orderbook?range=${state.selectedRange}`);
    state.marketTrades = await api(`/api/market/${encodeURIComponent(state.selectedMarket)}/trades`);
    const leak = await api(`/api/leakage-boundaries?market_id=${encodeURIComponent(state.selectedMarket)}`);
    state.leakage = leak.items || leak;

    const playbackRaw = Array.isArray(state.playback)
      ? state.playback
      : (Array.isArray(state.playback?.points) ? state.playback.points : (Array.isArray(state.playback?.items) ? state.playback.items : []));

    const playbackPoints = playbackRaw
      .map((p, idx) => {
        const ts = p.timestamp || p.ts || p.time || p.observed_at || p.snapshot_time;
        const price = toNum(p.price ?? p.mid_price ?? p.last_price ?? p.value ?? p.y, NaN);
        return {
          ...p,
          _idx: idx,
          timestamp: ts,
          price,
        };
      })
      .filter((p) => p.timestamp && Number.isFinite(p.price))
      .sort((a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime());

    chartMeta.playback = drawLineChart(el('playbackChart'), playbackPoints, (d) => d.price, {
      yLabel: 'Price',
      xLabel: 'Timestamp',
      yFormatter: (v) => toNum(v).toFixed(4),
      leakage: state.leakage,
      trades: state.marketTrades || [],
      tradePriceAccessor: (t) => {
        const direct = toNum(t.price ?? t.trade_price ?? t.fill_price ?? t.execution_price ?? t.entry_price ?? t.exit_price, NaN);
        if (Number.isFinite(direct)) return direct;
        return nearestPlaybackPriceByTimestamp(new Date(t.timestamp).getTime());
      },
    });

    wireHover('playbackChart', 'playback', (p) => {
      setText('playbackHover', `Hover: ${new Date(p.xTs).toISOString()} · price=${toNum(p.yVal).toFixed(4)}`);
    });

    const contributionRows = state.cumulativePnl.filter((r) => r.market_id === state.selectedMarket);
    const finalContribution = contributionRows.length
      ? toNum(contributionRows[contributionRows.length - 1].cumulative_pnl_usd ?? contributionRows[contributionRows.length - 1].cumulative_pnl, 0)
      : 0;
    setText('marketContribution', `Selected market ${state.selectedMarket} has ${state.marketTrades.length} canonical trade rows and current filtered cumulative contribution trace ending at ${formatMoney(finalContribution, 4)}.`);

    setText('playbackSource', `Source: /api/market/${state.selectedMarket}/playback + /api/market/${state.selectedMarket}/trades + /api/leakage-boundaries`);
    setText('playbackFreshness', `Freshness: ${new Date().toISOString()}`);
    setText('playbackScope', `Scope: ${state.selectedRange}`);

    renderOrderbookPanel();
    renderMarketList();
  }

  function renderPnlChart() {
    let running = 0;
    const pts = (state.cumulativePnl || [])
      .map((r, idx) => {
        const realized = toNum(r.realized_pnl_usd ?? r.realized_pnl ?? r.pnl ?? 0, 0);
        const cumulativeRaw = r.cumulative_pnl_usd ?? r.cumulative_pnl;
        const cumulative = Number.isFinite(Number(cumulativeRaw)) ? Number(cumulativeRaw) : (running + realized);
        running = cumulative;
        return {
          _idx: idx,
          timestamp: r.timestamp,
          cumulative_pnl: cumulative,
          market_id: r.market_id,
          strategy_id: r.strategy_id,
          realized_pnl: realized,
        };
      })
      .filter((p) => p.timestamp)
      .sort((a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime());

    chartMeta.pnl = drawLineChart(el('pnlChart'), pts, (d) => d.cumulative_pnl, {
      yLabel: 'Cumulative PnL ($)',
      xLabel: 'Timestamp',
      yFormatter: (v) => formatMoney(v, 2),
      forceIncludeZeroY: true,
    });

    setText('pnlSource', 'Source: /api/pnl/cumulative');
    setText('pnlFreshness', `Freshness: ${new Date().toISOString()}`);
    setText('pnlScope', `Scope: ${state.selectedStrategy || 'all operable strategies'}`);

    if (!pts.length) {
      setText('pnlDrilldown', `No canonical trades are currently attributed to ${state.selectedStrategy || 'this strategy filter'} in the active dataset window.`);
    }

    wireHover('pnlChart', 'pnl', (p) => {
      const d = p.d;
      setText('pnlDrilldown', `Hover @ ${new Date(p.xTs).toISOString()} | market=${d.market_id || '—'} | strategy=${d.strategy_id || '—'} | realized=${formatMoney(d.realized_pnl, 4)} | cumulative=${formatMoney(d.cumulative_pnl, 4)}`);
    });

    el('pnlChart').onclick = (ev) => {
      if (!chartMeta.pnl || !chartMeta.pnl.points.length) return;
      const rect = el('pnlChart').getBoundingClientRect();
      const x = (ev.clientX - rect.left) * (el('pnlChart').width / rect.width);
      const p = nearestChartPoint(chartMeta.pnl, x);
      if (!p) return;
      const d = p.d;
      setText('pnlDrilldown', `Trade event @ ${new Date(p.xTs).toISOString()} | market=${d.market_id} | strategy=${d.strategy_id} | realized=${formatMoney(d.realized_pnl, 4)} | cumulative=${formatMoney(d.cumulative_pnl, 4)}`);
      if (state.selectedMarket !== d.market_id) {
        state.selectedMarket = d.market_id;
        renderMarketList();
        refreshMarketPanels();
      }
    };
  }

  async function init() {
    try {
      const [markets, registry, summaries] = await Promise.all([
        api('/api/markets'),
        api('/api/strategy-registry'),
        api('/api/strategy-summaries'),
      ]);
      state.markets = markets || [];
      state.strategyRegistry = registry || [];
      state.strategySummaries = summaries || [];

      renderStrategySelector();
      renderStrategyOverview();
      renderMarketList();
      await refreshPnlData();
      renderPnlChart();
      renderStrategyPnlTable();
      renderPortfolioDiagnostics();
      await refreshMarketPanels();

      setText('apiStatus', `API: connected (${API_BASE})`);

      const sortSelect = el('strategyPnlSort');
      if (sortSelect) {
        sortSelect.value = state.strategyPnlSort;
        sortSelect.onchange = () => {
          state.strategyPnlSort = sortSelect.value;
          renderStrategyPnlTable();
        };
      }

      const profitableOnly = el('strategyPnlProfitableOnly');
      if (profitableOnly) {
        profitableOnly.checked = state.strategyPnlProfitableOnly;
        profitableOnly.onchange = () => {
          state.strategyPnlProfitableOnly = !!profitableOnly.checked;
          renderStrategyPnlTable();
        };
      }

      document.querySelectorAll('.range-btn').forEach((b) => {
        b.onclick = async () => {
          document.querySelectorAll('.range-btn').forEach((x) => x.classList.remove('active'));
          b.classList.add('active');
          state.selectedRange = b.dataset.range;
          await refreshMarketPanels();
        };
      });
    } catch (err) {
      console.error(err);
      setText('apiStatus', `API error: ${err.message}`);
    }
  }

  init();
})();
