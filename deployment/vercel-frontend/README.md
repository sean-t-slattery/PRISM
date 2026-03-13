# PRISM Dashboard Overhaul Frontend (Vercel)

Static vanilla JS frontend for dashboard truth-and-observability overhaul.

## Run locally

```bash
cd deployment/vercel-frontend
python3 -m http.server 4173
```

Set API base before load if needed:

```html
<script>window.__API_BASE__='http://localhost:8000';</script>
```

## Panels included
- Strategy overview + layman explanation
- Market list and selector
- Market playback chart (day/week/full)
- Leakage filter overlays
- Trade markers (BUY/SELL + YES/NO)
- Cumulative PnL chart with click drilldown
- Per-strategy PnL table
