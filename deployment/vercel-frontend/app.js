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
    contextSnapshot: null,
    savedViews: [],
    analytics: {},
    compareStrategies: [],
    linkedBrush: null,
    marketTrades: [],
    playback: [],
    leakage: [],
    orderbook: [],
  };

  const chartMeta = {
    pnl: null,
    playback: null,
    selectedStrategy: null,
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

  function showTooltip(text, clientX, clientY) {
    const tip = el('chartTooltip');
    if (!tip) return;
    tip.textContent = text;
    tip.style.display = 'block';
    tip.style.left = `${clientX + 12}px`;
    tip.style.top = `${clientY + 12}px`;
  }

  function hideTooltip() {
    const tip = el('chartTooltip');
    if (!tip) return;
    tip.style.display = 'none';
  }

  function parseStrategyId(strategyId) {
    const sid = String(strategyId || '');
    const side = sid.includes('STRAT_YES') ? 'YES bias' : (sid.includes('STRAT_NO') ? 'NO bias' : 'Mixed bias');
    const t = (sid.match(/_t([0-9.]+)/) || [])[1] || '?';
    const u = (sid.match(/_u([0-9.]+)/) || [])[1] || '?';
    const v = (sid.match(/_v([0-9.]+)/) || [])[1] || '?';
    const pc = (sid.match(/_pc([0-9.]+)/) || [])[1] || '?';
    return { side, t, u, v, pc };
  }

  function marketDisplayName(m) {
    const direct = m.market_display_name || m.market_name || m.name || m.title || m.question || m.event_name;
    if (direct) return String(direct);
    const id = String(m.market_id || '');
    const inxy = id.match(/^KXINXY-(\d{2})([A-Z]{3})(\d{2})-B(\d+)/);
    if (inxy) {
      const yy = inxy[1]; const mon = inxy[2]; const dd = inxy[3]; const strike = inxy[4];
      return `INXY ${mon} ${dd} 20${yy} above ${strike}`;
    }
    const parts = id.split('-');
    return parts[parts.length - 1] || id;
  }

  function formatMaybe(v) {
    if (v === null || v === undefined || v === '') return '—';
    if (typeof v === 'number') return Number.isFinite(v) ? v.toFixed(4) : '—';
    return String(v);
  }

  function shortJson(obj) {
    return JSON.stringify(obj, null, 2);
  }

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(String(text || ''));
    } catch (_) {
      // no-op fallback
    }
  }

  async function api(path) {
    const r = await fetch(`${API_BASE}${path}`);
    if (!r.ok) throw new Error(`${path} -> ${r.status}`);
    const payload = await r.json();
    if (payload.ok === false) throw new Error(payload.error?.message || 'API error');
    return payload.data ?? payload;
  }

  async function optionalApi(path, fallback = null) {
    try {
      return await api(path);
    } catch (_) {
      return fallback;
    }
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

    const leakageRows = (options.leakage || []).filter((w) => w && w.start_time && w.end_time);
    leakageRows.forEach((w) => {
      const x1 = x(new Date(w.start_time).getTime());
      const x2 = x(new Date(w.end_time).getTime());
      ctx.fillStyle = 'rgba(210, 153, 34, 0.22)';
      ctx.fillRect(Math.min(x1, x2), pad.t, Math.abs(x2 - x1), H - pad.t - pad.b);
    });

    if (options.showLeakageEmptyNotice && !leakageRows.length) {
      ctx.fillStyle = '#d29922';
      ctx.font = '11px sans-serif';
      ctx.fillText('No leakage windows for this market/range.', pad.l + 8, pad.t + 14);
    }

    if (options.highlightTs && Number.isFinite(options.highlightTs)) {
      const hx = x(options.highlightTs);
      ctx.strokeStyle = 'rgba(247,120,186,0.9)';
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.moveTo(hx, pad.t);
      ctx.lineTo(hx, H - pad.b);
      ctx.stroke();
      ctx.setLineDash([]);
    }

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
      if (p) onPoint(p, ev);
    };

    canvas.onmouseleave = () => {
      hideTooltip();
    };
  }

  function renderStrategySelector() {
    const select = el('strategySelect');
    select.innerHTML = '';
    state.strategyRegistry.forEach((row, idx) => {
      const strategyId = row.strategy_spec_id || row.strategy_id;
      const p = parseStrategyId(strategyId);
      const opt = document.createElement('option');
      opt.value = strategyId;
      opt.textContent = `${p.side} · t=${p.t} u=${p.u} v=${p.v} pc=${p.pc}`;
      if (!state.selectedStrategy && idx === 0) state.selectedStrategy = strategyId;
      select.appendChild(opt);
    });
    select.value = state.selectedStrategy || '';
    select.onchange = async () => {
      state.selectedStrategy = select.value;
      renderStrategyOverview();
      renderSelectedStrategyPnlChart();
      renderCompareMode();
      renderContextBar();
      await refreshMarketPanels();
    };
  }

  function renderStrategyOverview() {
    const row = state.strategyRegistry.find((r) => (r.strategy_spec_id || r.strategy_id) === state.selectedStrategy) || state.strategyRegistry[0];
    const strategyId = row?.strategy_spec_id || row?.strategy_id;
    const summary = state.strategySummaries.find((s) => s.strategy_id === strategyId);
    const p = parseStrategyId(strategyId);

    setText('strategySummary', strategyId ? `${p.side} strategy · threshold ${p.t} · persistence ${p.u} · horizon ${p.v} · cap ${p.pc}` : 'No strategy loaded');
    setText('laymanExplanation', summary?.layman_description || `This strategy looks for ${p.side.replace(' bias','')} opportunities using a threshold of ${p.t}, persistence ${p.u}, horizon ${p.v}, and position cap ${p.pc}. Different strategies exist because we deploy a parameter grid and evaluate which combinations remain robust.`);
    setText('strategyContexts', row ? `Allowed contexts: ${row.allowed_market_event_context || 'not provided'}` : '');
    setText('strategyDiffExplanation', `Why many strategies? They are calibration candidates across parameter combinations. This one differs by side=${p.side}, threshold=${p.t}, persistence=${p.u}, horizon=${p.v}, cap=${p.pc}.`);
    setText('overviewSource', 'Source: /api/strategy-registry + /api/strategy-summaries');
    setText('overviewFreshness', `Freshness: ${new Date().toISOString()}`);
    setText('overviewScope', 'Scope: operable strategies only');
    renderNamingCards();
  }

  function renderSelectedStrategyPnlChart() {
    const pts = (state.cumulativePnlAll || [])
      .filter((r) => String(r.strategy_id) === String(state.selectedStrategy))
      .map((r) => ({
        timestamp: r.timestamp,
        cumulative_pnl: toNum(r.cumulative_pnl_usd ?? r.cumulative_pnl, 0),
        realized_pnl: toNum(r.realized_pnl_usd ?? r.realized_pnl, 0),
        market_id: r.market_id,
        strategy_id: r.strategy_id,
      }))
      .sort((a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime());

    chartMeta.selectedStrategy = drawLineChart(el('selectedStrategyPnlChart'), pts, (d) => d.cumulative_pnl, {
      yLabel: 'Strategy PnL ($)',
      xLabel: 'Timestamp',
      yFormatter: (v) => formatMoney(v, 2),
      forceIncludeZeroY: true,
      lineColor: '#d29922',
    });

    wireHover('selectedStrategyPnlChart', 'selectedStrategy', (p, ev) => {
      const d = p.d;
      showTooltip(`${new Date(p.xTs).toISOString()}\n${d.strategy_id}\nCumulative: ${formatMoney(d.cumulative_pnl, 4)}\nRealized: ${formatMoney(d.realized_pnl, 4)}`, ev.clientX, ev.clientY);
      setText('selectedStrategyPnlHover', `Selected strategy hover: ${new Date(p.xTs).toISOString()} · cumulative=${formatMoney(d.cumulative_pnl, 4)}`);
    });
  }

  function renderMarketSelector() {
    const select = el('marketSelect');
    select.innerHTML = '';

    state.markets.forEach((m, idx) => {
      const opt = document.createElement('option');
      opt.value = m.market_id;
      const label = marketDisplayName(m);
      opt.textContent = `${label} · ${m.market_id}`;
      if (!state.selectedMarket && idx === 0) state.selectedMarket = m.market_id;
      select.appendChild(opt);
    });

    select.value = state.selectedMarket || '';
    select.onchange = async () => {
      state.selectedMarket = select.value;
      renderNamingCards();
      renderContextBar();
      await refreshMarketPanels();
    };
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
    state.cumulativePnl = state.cumulativePnlAll;

    try {
      const matrix = await api('/api/pnl/strategy-matrix');
      state.strategyPnlMatrix = matrix.items || matrix || [];
    } catch (_) {
      state.strategyPnlMatrix = buildStrategyMatrixFallback();
    }
  }

  function renderContextBar() {
    const ctx = state.contextSnapshot || {};
    setText('ctxStrategy', state.selectedStrategy || ctx.selected_strategy || '—');
    setText('ctxMarket', state.selectedMarket || ctx.selected_market || '—');
    setText('ctxRange', state.selectedRange || ctx.date_range || 'full');
    setText('ctxCapitalMode', ctx.capital_mode || 'shared_300_base');
    setText('ctxLeakageMode', ctx.leakage_mode || 'explicit_boundaries');
  }

  function renderSavedViews() {
    const select = el('savedViewSelect');
    if (!select) return;
    const items = state.savedViews || [];
    select.innerHTML = '';

    const empty = document.createElement('option');
    empty.value = '';
    empty.textContent = items.length ? 'Choose a saved view' : 'Saved views unavailable';
    select.appendChild(empty);

    items.forEach((v) => {
      const opt = document.createElement('option');
      opt.value = v.id || '';
      opt.textContent = v.label || v.id || 'Unnamed view';
      select.appendChild(opt);
    });

    select.onchange = async () => {
      const chosen = items.find((x) => String(x.id) === String(select.value));
      if (!chosen) return;
      if (chosen.strategy_id) state.selectedStrategy = chosen.strategy_id;
      if (chosen.market_id) state.selectedMarket = chosen.market_id;
      if (chosen.range) state.selectedRange = chosen.range;
      renderContextBar();
      renderStrategySelector();
      renderStrategyOverview();
      renderSelectedStrategyPnlChart();
      renderMarketSelector();
      await refreshMarketPanels();
    };
  }

  function renderNamingCards() {
    const m = state.markets.find((x) => String(x.market_id) === String(state.selectedMarket)) || {};
    setText('strategyHumanLabel', parseStrategyId(state.selectedStrategy).side + ` · ${state.selectedStrategy || '—'}`);
    setText('strategyRawId', state.selectedStrategy || '—');
    setText('marketHumanLabel', marketDisplayName(m));
    setText('marketRawId', state.selectedMarket || '—');

    const sBtn = el('copyStrategyIdBtn');
    if (sBtn) sBtn.onclick = () => copyText(state.selectedStrategy || '');
    const mBtn = el('copyMarketIdBtn');
    if (mBtn) mBtn.onclick = () => copyText(state.selectedMarket || '');
  }

  function renderCompareMode() {
    const picker = el('comparePicker');
    const cards = el('compareCards');
    if (!picker || !cards) return;
    picker.innerHTML = '';
    cards.innerHTML = '';

    const topRows = [...(state.strategyPnlMatrix || [])]
      .sort((a, b) => toNum(b.realized_pnl_usd ?? b.last_cumulative_pnl, 0) - toNum(a.realized_pnl_usd ?? a.last_cumulative_pnl, 0))
      .slice(0, 12);

    topRows.forEach((row) => {
      const id = row.strategy_id;
      const label = document.createElement('label');
      label.className = 'small';
      label.innerHTML = `<input type="checkbox" value="${id}" ${state.compareStrategies.includes(id) ? 'checked' : ''}/> ${id}`;
      picker.appendChild(label);
    });

    picker.querySelectorAll('input[type="checkbox"]').forEach((box) => {
      box.onchange = () => {
        const selected = [...picker.querySelectorAll('input[type="checkbox"]:checked')].map((n) => n.value).slice(0, 4);
        state.compareStrategies = selected;
        renderCompareMode();
      };
    });

    (state.compareStrategies || []).forEach((sid) => {
      const row = (state.strategyPnlMatrix || []).find((r) => String(r.strategy_id) === String(sid));
      if (!row) return;
      const div = document.createElement('div');
      div.className = 'compare-card';
      div.innerHTML = `<div class="small">${sid}</div><div class="lead ${toNum(row.realized_pnl_usd,0)>=0?'positive':'negative'}">${formatMoney(row.realized_pnl_usd ?? row.last_cumulative_pnl, 4)}</div><div class="small">Trades: ${row.count} · Win: ${toNum(row.win_rate_pct,0).toFixed(2)}%</div>`;
      cards.appendChild(div);
    });
  }

  function renderAnalyticsSuite() {
    const bind = (id, payload, formatter = shortJson) => {
      const node = el(id);
      if (!node) return;
      if (!payload) {
        node.textContent = 'Unavailable';
        return;
      }
      node.textContent = formatter(payload);
    };

    bind('analyticsAttribution', state.analytics.attribution, (p) => `Portfolio total: ${formatMoney(p.portfolio_total,4)}\nFees: ${formatMoney(p.fees_total_usd,4)}\nLeakage-window pnl: ${formatMoney(p.leakage_window_pnl_usd,4)}\nTop strategy: ${(p.strategy_contributions||[])[0]?.strategy_id || '—'}`);
    bind('analyticsRisk', state.analytics.risk, (p) => `Max DD: ${formatMoney(p.portfolio?.max_drawdown_usd,4)}\nExpectancy: ${formatMoney(p.portfolio?.expectancy_usd,4)}\nStrategies: ${(p.by_strategy||[]).length}`);
    bind('analyticsLeakageCf', state.analytics.leakageCounterfactual, (p) => `With guardrail: ${formatMoney(p.pnl_with_leakage_guardrail,4)}\nWithout guardrail: ${formatMoney(p.pnl_without_leakage_guardrail,4)}\nDelta: ${formatMoney(p.guardrail_delta,4)}`);
    bind('analyticsStability', state.analytics.stability, (p) => `Rows: ${(p.items||[]).length}\nSample: ${(p.items||[])[0]?.strategy_id || '—'}`);
    bind('analyticsParameter', state.analytics.parameterHeatmap, (p) => `Cells: ${(p.items||[]).length}\nSurface sample: ${(p.items||[])[0]?.surface || '—'}`);
    bind('analyticsExecution', state.analytics.executionRealism, (p) => `Avg fee: ${formatMoney(p.avg_fee_usd,4)}\nAvg slippage: ${formatMaybe(p.avg_slippage_bps)} bps\nAvg fill ratio: ${formatMaybe(p.avg_fill_ratio)}`);
    bind('analyticsCapacity', state.analytics.capacity, (p) => `Utilization: ${formatMaybe(p.utilization_ratio)}\nTop concentration: ${formatMaybe(p.top_strategy_concentration_ratio)}\nGross notional: ${formatMoney(p.gross_notional_usd,4)}`);
    bind('analyticsWalkforward', state.analytics.walkforward, (p) => shortJson((p.items||[])));
    bind('analyticsPerf', state.analytics.perf, (p) => `Markets indexed: ${(p.items||[]).length}\nMethod: ${(p.items||[])[0]?.method || '—'}`);
    bind('analyticsDataQuality', state.analytics.dataQuality, (p) => `Confidence: ${formatMaybe(p.confidence_score)} (${p.confidence_band || '—'})\nMissing depth markets: ${p.checks?.missing_depth_markets ?? '—'}`);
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
      showLeakageEmptyNotice: true,
      highlightTs: state.linkedBrush?.timestamp || null,
      trades: state.marketTrades || [],
      tradePriceAccessor: (t) => {
        const direct = toNum(t.price ?? t.trade_price ?? t.fill_price ?? t.execution_price ?? t.entry_price ?? t.exit_price, NaN);
        if (Number.isFinite(direct)) return direct;
        return nearestPlaybackPriceByTimestamp(new Date(t.timestamp).getTime());
      },
    });

    wireHover('playbackChart', 'playback', (p, ev) => {
      showTooltip(`${new Date(p.xTs).toISOString()}\nPrice: ${toNum(p.yVal).toFixed(4)}`, ev.clientX, ev.clientY);
    });

    const contributionRows = state.cumulativePnlAll.filter((r) => r.market_id === state.selectedMarket);
    const finalContribution = contributionRows.length
      ? toNum(contributionRows[contributionRows.length - 1].cumulative_pnl_usd ?? contributionRows[contributionRows.length - 1].cumulative_pnl, 0)
      : 0;
    setText('marketContribution', `Selected market ${marketDisplayName(state.markets.find((m) => m.market_id === state.selectedMarket) || { market_id: state.selectedMarket })} (${state.selectedMarket}) has ${state.marketTrades.length} canonical trade rows and all-strategy cumulative contribution ending at ${formatMoney(finalContribution, 4)}.`);
    setText('linkedBrushStatus', state.linkedBrush ? `Linked brush: ${new Date(state.linkedBrush.timestamp).toISOString()} · strategy=${state.linkedBrush.strategy_id} · market=${state.linkedBrush.market_id}` : 'Linked brush context will appear here.');

    const leakageRows = (state.leakage || []).filter((w) => w && w.start_time && w.end_time);
    if (leakageRows.length) {
      const first = leakageRows[0];
      setText('leakageStatus', `Leakage boundaries shown (${leakageRows.length}). Source: ${first.source || 'unknown'} · explicit=${String(first.is_explicit)}`);
    } else {
      setText('leakageStatus', 'No leakage windows for this market/range.');
    }

    setText('playbackSource', `Source: /api/market/${state.selectedMarket}/playback + /api/market/${state.selectedMarket}/trades + /api/leakage-boundaries`);
    setText('playbackFreshness', `Freshness: ${new Date().toISOString()}`);
    setText('playbackScope', `Scope: ${state.selectedRange}`);

    renderOrderbookPanel();
    renderMarketSelector();
  }

  function renderPnlChart() {
    const canvas = el('pnlChart');
    const ctx = canvas.getContext('2d');
    const W = canvas.width;
    const H = canvas.height;
    const pad = { l: 56, r: 20, t: 20, b: 35 };

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#0f141b';
    ctx.fillRect(0, 0, W, H);

    const rows = (state.cumulativePnlAll || [])
      .map((r) => ({
        timestamp: r.timestamp,
        xTs: new Date(r.timestamp).getTime(),
        strategy_id: String(r.strategy_id || ''),
        market_id: r.market_id,
        realized_pnl: toNum(r.realized_pnl_usd ?? r.realized_pnl, 0),
        cumulative_pnl: toNum(r.cumulative_pnl_usd ?? r.cumulative_pnl, NaN),
      }))
      .filter((r) => Number.isFinite(r.xTs) && Number.isFinite(r.cumulative_pnl) && r.strategy_id)
      .sort((a, b) => a.xTs - b.xTs);

    if (!rows.length) {
      ctx.fillStyle = '#8b949e';
      ctx.font = '12px sans-serif';
      ctx.fillText('No cumulative PnL rows available.', 20, 24);
      return;
    }

    const minX = Math.min(...rows.map((r) => r.xTs));
    const maxX = Math.max(...rows.map((r) => r.xTs));
    let minY = Math.min(0, ...rows.map((r) => r.cumulative_pnl));
    let maxY = Math.max(0, ...rows.map((r) => r.cumulative_pnl));
    if (minY === maxY) { minY -= 0.01; maxY += 0.01; }

    const x = (v) => pad.l + ((v - minX) / ((maxX - minX) || 1)) * (W - pad.l - pad.r);
    const y = (v) => H - pad.b - ((v - minY) / ((maxY - minY) || 1)) * (H - pad.t - pad.b);

    // axes + y ticks
    ctx.strokeStyle = '#30363d';
    ctx.beginPath();
    ctx.moveTo(pad.l, pad.t);
    ctx.lineTo(pad.l, H - pad.b);
    ctx.lineTo(W - pad.r, H - pad.b);
    ctx.stroke();

    ctx.font = '11px sans-serif';
    for (let i = 0; i <= 4; i += 1) {
      const t = i / 4;
      const v = maxY - (maxY - minY) * t;
      const py = pad.t + (H - pad.t - pad.b) * t;
      ctx.strokeStyle = 'rgba(139,148,158,0.18)';
      ctx.beginPath();
      ctx.moveTo(pad.l, py);
      ctx.lineTo(W - pad.r, py);
      ctx.stroke();
      ctx.fillStyle = '#8b949e';
      ctx.fillText(formatMoney(v, 2), 6, py + 4);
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

    // group by strategy and draw one line per strategy
    const byStrategy = new Map();
    rows.forEach((r) => {
      if (!byStrategy.has(r.strategy_id)) byStrategy.set(r.strategy_id, []);
      byStrategy.get(r.strategy_id).push(r);
    });

    const palette = ['#58a6ff', '#3fb950', '#d29922', '#a371f7', '#f778ba', '#79c0ff', '#ffa657', '#7ee787'];
    let pIdx = 0;
    const hoverPoints = [];
    byStrategy.forEach((series, sid) => {
      const color = palette[pIdx % palette.length];
      pIdx += 1;
      ctx.strokeStyle = color;
      ctx.lineWidth = sid === state.selectedStrategy ? 2.5 : 1.2;
      ctx.beginPath();
      series.forEach((r, i) => {
        const px = x(r.xTs); const py = y(r.cumulative_pnl);
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        hoverPoints.push({ d: r, xTs: r.xTs, yVal: r.cumulative_pnl, px, py });
      });
      ctx.stroke();
    });

    ctx.fillStyle = '#8b949e';
    ctx.fillText('Cumulative PnL ($) · all strategies concurrently', 6, 12);
    ctx.fillText('Timestamp', W - 90, H - 8);

    chartMeta.pnl = { points: hoverPoints.sort((a, b) => a.px - b.px) };

    setText('pnlSource', 'Source: /api/pnl/cumulative');
    setText('pnlFreshness', `Freshness: ${new Date().toISOString()}`);
    setText('pnlScope', 'Scope: all operable strategies concurrently');

    wireHover('pnlChart', 'pnl', (p, ev) => {
      const d = p.d;
      showTooltip(`${new Date(p.xTs).toISOString()}\n${d.strategy_id}\nMarket: ${d.market_id || '—'}\nRealized: ${formatMoney(d.realized_pnl, 4)}\nCumulative: ${formatMoney(d.cumulative_pnl, 4)}`, ev.clientX, ev.clientY);
      setText('pnlDrilldown', `Hover @ ${new Date(p.xTs).toISOString()} | market=${d.market_id || '—'} | strategy=${d.strategy_id || '—'} | realized=${formatMoney(d.realized_pnl, 4)} | cumulative=${formatMoney(d.cumulative_pnl, 4)}`);
    });

    el('pnlChart').onclick = (ev) => {
      if (!chartMeta.pnl || !chartMeta.pnl.points.length) return;
      const rect = el('pnlChart').getBoundingClientRect();
      const xCoord = (ev.clientX - rect.left) * (el('pnlChart').width / rect.width);
      const p = nearestChartPoint(chartMeta.pnl, xCoord);
      if (!p) return;
      const d = p.d;
      state.selectedStrategy = d.strategy_id;
      state.linkedBrush = { timestamp: p.xTs, strategy_id: d.strategy_id, market_id: d.market_id };
      const strategySelect = el('strategySelect');
      if (strategySelect) strategySelect.value = d.strategy_id;
      renderStrategyOverview();
      renderSelectedStrategyPnlChart();
      renderContextBar();
      if (state.selectedMarket !== d.market_id) {
        state.selectedMarket = d.market_id;
        renderMarketSelector();
      }
      refreshMarketPanels();
    };
  }

  async function init() {
    try {
      const [markets, registry, summaries, context, savedViews, attribution, risk, leakageCf, stability, parameterHeatmap, executionRealism, capacity, walkforward, perf, dataQuality] = await Promise.all([
        api('/api/markets'),
        api('/api/strategy-registry'),
        api('/api/strategy-summaries'),
        optionalApi('/api/context', null),
        optionalApi('/api/saved-views', { items: [] }),
        optionalApi('/api/analytics/attribution', null),
        optionalApi('/api/analytics/risk', null),
        optionalApi('/api/analytics/leakage-counterfactual', null),
        optionalApi('/api/analytics/stability', null),
        optionalApi('/api/analytics/parameter-heatmap', null),
        optionalApi('/api/analytics/execution-realism', null),
        optionalApi('/api/analytics/capacity', null),
        optionalApi('/api/analytics/walkforward', null),
        optionalApi('/api/analytics/perf', null),
        optionalApi('/api/analytics/data-quality', null),
      ]);
      state.markets = markets || [];
      state.strategyRegistry = registry || [];
      state.strategySummaries = summaries || [];
      state.contextSnapshot = context || null;
      state.savedViews = savedViews?.items || savedViews || [];
      state.analytics = {
        attribution,
        risk,
        leakageCounterfactual: leakageCf,
        stability,
        parameterHeatmap,
        executionRealism,
        capacity,
        walkforward,
        perf,
        dataQuality,
      };
      if (!state.selectedStrategy && context?.selected_strategy) state.selectedStrategy = context.selected_strategy;
      if (!state.selectedMarket && context?.selected_market) state.selectedMarket = context.selected_market;
      if (context?.date_range) state.selectedRange = context.date_range;

      renderStrategySelector();
      renderStrategyOverview();
      renderMarketSelector();
      renderSavedViews();
      await refreshPnlData();
      renderContextBar();
      renderPnlChart();
      renderSelectedStrategyPnlChart();
      renderStrategyPnlTable();
      renderPortfolioDiagnostics();
      renderCompareMode();
      renderAnalyticsSuite();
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
          renderContextBar();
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
