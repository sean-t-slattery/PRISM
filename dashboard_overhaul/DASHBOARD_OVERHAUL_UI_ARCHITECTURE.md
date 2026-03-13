# DASHBOARD_OVERHAUL_UI_ARCHITECTURE

## Canonical deployment folders
- Frontend: `deployment/vercel-frontend/`
- Backend: `deployment/render-backend/`

## Frontend layout
1. Topbar: title + backend connectivity state
2. Strategy Overview panel
3. Markets panel
4. Market Playback panel
5. Cumulative PnL panel
6. Per-Strategy PnL panel

## Data contracts
Frontend reads only backend APIs. Backend reads only `dashboard_overhaul/data/*`.

## Decision questions answered
- What happened? -> playback + pnl panels
- What strategy did it? -> strategy overview + drilldown
- What market did it happen in? -> market selector + drilldown
- When did it happen? -> chart timestamps
- Why did PnL move? -> trade marker + realized pnl drilldown
- Where is leakage filtering applied? -> amber playback bands
