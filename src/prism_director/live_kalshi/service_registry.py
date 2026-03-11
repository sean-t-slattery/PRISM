from __future__ import annotations

from dataclasses import dataclass

from src.prism_director.live_kalshi.kill_switch import GlobalKillSwitchService
from src.prism_director.live_kalshi.paper_order_router import PaperOrderRouter
from src.prism_director.live_kalshi.state_store import PersistentStateStore


@dataclass
class LiveInfraServices:
    kill_switch: GlobalKillSwitchService
    state_store: PersistentStateStore
    paper_order_router: PaperOrderRouter


def build_live_infra_services(*, kill_switch_path: str, state_store_path: str, paper_orders_path: str) -> LiveInfraServices:
    return LiveInfraServices(
        kill_switch=GlobalKillSwitchService(kill_switch_path),
        state_store=PersistentStateStore(state_store_path),
        paper_order_router=PaperOrderRouter(paper_orders_path),
    )
