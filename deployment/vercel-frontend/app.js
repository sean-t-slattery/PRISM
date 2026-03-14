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

  const el = (id) => document.getElementById(id);
  const setText = (id, text) => {
    const node = el(id);
    if (node) node.textContent = text;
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
    const pad = { l: 50, r: 20, t: 20, b: 35 };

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
      return;
    }

    const xs = points.map((d) => new Date(d.timestamp).getTime());
    const ys = points.map(yAccessor);
    const minX = Math.min(...xs), maxX = Math.max(...xs);
    const minY = Math.min(...ys), maxY = Math.max(...ys);
    const x = (v) => pad.l + ((v - minX) / ((maxX - minX) || 1)) * (W - pad.l - pad.r);
    const y = (v) => H - pad.b - ((v - minY) / ((maxY - minY) || 1)) * (H - pad.t - pad.b);

    (options.leakage || []).forEach((w) => {
      if (!w.start_time || !w.end_time) return;
      const x1 = x(new Date(w.start_time).getTime());
      const x2 = x(new Date(w.end_time).getTime());
      ctx.fillStyle = 'rgba(210, 153, 34, 0.22)';
      ctx.fillRect(Math.min(x1, x2), pad.t, Math.abs(x2 - x1), H - pad.t - pad.b);
    });

    ctx.strokeStyle = '#58a6ff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    points.forEach((p, i) => {
      const px = x(new Date(p.timestamp).getTime());
      const py = y(yAccessor(p));
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();

    (options.trades || []).forEach((t) => {
      const px = x(new Date(t.timestamp).getTime());
      const py = y(options.tradePriceAccessor ? options.tradePriceAccessor(t) : yAccessor(points[points.length - 1]));
      const buy = String(t.action).toUpperCase() === 'BUY';
      const yes = String(t.contract_side).toUpperCase() === 'YES';
      ctx.fillStyle = buy ? '#3fb950' : '#f85149';
      ctx.beginPath();
      ctx.arc(px, py, 4, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = yes ? '#9be9a8' : '#ffb3b3';
      ctx.font = '10px sans-serif';
      ctx.fillText(`${t.action}/${t.contract_side}`, px + 6, py - 6);
    });

    ctx.fillStyle = '#8b949e';
    ctx.font = '11px sans-serif';
    ctx.fillText(options.yLabel || '', 6, 12);
    ctx.fillText(options.xLabel || 'time', W - 60, H - 8);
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
        tr.innerHTML = `<td title="Last update: ${r.lastTs || 'n/a'}">${r.sid}</td><td>${r.trades}</td><td>${r.pnl.toFixed(4)}</td><td>${r.winRate.toFixed(1)}%</td><td>${r.status}</td>`;
        body.appendChild(tr);
      });
    }

    const generatedAt = (state.strategyPnlMatrix[0] && state.strategyPnlMatrix[0].generated_at) || new Date().toISOString();
    setText('strategyPnlSource', 'Source: /api/pnl/strategy-matrix');
    setText('strategyPnlFreshness', `Freshness: ${generatedAt}`);
    setText('strategyPnlScope', `Scope: all operable strategies (sorted: ${state.strategyPnlSort})`);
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

  async function refreshMarketPanels() {
    if (!state.selectedMarket) return;
    state.playback = await api(`/api/market/${encodeURIComponent(state.selectedMarket)}/playback?range=${state.selectedRange}`);
    state.orderbook = await api(`/api/market/${encodeURIComponent(state.selectedMarket)}/orderbook?range=${state.selectedRange}`);
    state.marketTrades = await api(`/api/market/${encodeURIComponent(state.selectedMarket)}/trades`);
    const leak = await api(`/api/leakage-boundaries?market_id=${encodeURIComponent(state.selectedMarket)}`);
    state.leakage = leak.items || leak;

    const playbackPoints = (state.playback || []).map((p) => ({ ...p, price: Number(p.price ?? 0.5) }));
    drawLineChart(el('playbackChart'), playbackPoints, (d) => d.price, {
      yLabel: 'Price',
      xLabel: 'Timestamp',
      leakage: state.leakage,
      trades: state.marketTrades || [],
      tradePriceAccessor: (t) => Number(t.price ?? 0.5),
    });

    const contributionRows = state.cumulativePnl.filter((r) => r.market_id === state.selectedMarket);
    const finalContribution = contributionRows.length ? contributionRows[contributionRows.length - 1].cumulative_pnl : 0;
    setText('marketContribution', `Selected market ${state.selectedMarket} has ${state.marketTrades.length} canonical trade rows and current filtered cumulative contribution trace ending at ${Number(finalContribution || 0).toFixed(4)}.`);

    setText('playbackSource', `Source: /api/market/${state.selectedMarket}/playback + /api/market/${state.selectedMarket}/trades + /api/leakage-boundaries`);
    setText('playbackFreshness', `Freshness: ${new Date().toISOString()}`);
    setText('playbackScope', `Scope: ${state.selectedRange}`);

    renderOrderbookPanel();
    renderMarketList();
  }

  function renderPnlChart() {
    const pts = (state.cumulativePnl || []).map((r) => ({
      timestamp: r.timestamp,
      cumulative_pnl: Number(r.cumulative_pnl ?? 0),
      market_id: r.market_id,
      strategy_id: r.strategy_id,
      realized_pnl: Number(r.realized_pnl ?? 0),
    }));
    drawLineChart(el('pnlChart'), pts, (d) => d.cumulative_pnl, { yLabel: 'Cumulative PnL', xLabel: 'Timestamp' });

    setText('pnlSource', 'Source: /api/pnl/cumulative');
    setText('pnlFreshness', `Freshness: ${new Date().toISOString()}`);
    setText('pnlScope', `Scope: ${state.selectedStrategy || 'all operable strategies'}`);

    if (!pts.length) {
      setText('pnlDrilldown', `No canonical trades are currently attributed to ${state.selectedStrategy || 'this strategy filter'} in the active dataset window.`);
    }

    el('pnlChart').onclick = (ev) => {
      if (!pts.length) return;
      const rect = el('pnlChart').getBoundingClientRect();
      const x = ev.clientX - rect.left;
      const idx = Math.max(0, Math.min(pts.length - 1, Math.round((x / rect.width) * (pts.length - 1))));
      const p = pts[idx];
      setText('pnlDrilldown', `Trade event @ ${p.timestamp} | market=${p.market_id} | strategy=${p.strategy_id} | realized=${p.realized_pnl.toFixed(4)} | cumulative=${p.cumulative_pnl.toFixed(4)}`);
      if (state.selectedMarket !== p.market_id) {
        state.selectedMarket = p.market_id;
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
