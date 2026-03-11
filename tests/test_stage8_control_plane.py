from src.prism_director.stage8.control_plane import ControlPlaneConfig, PretradeValidator, TriggerEngine


def _cfg() -> ControlPlaneConfig:
    return ControlPlaneConfig(
        market_whitelist={"MKT-1"},
        account_capital={"acct": 100.0},
        max_notional_per_order=80.0,
    )


def _base_row():
    return {
        "order_id": "o1",
        "account_id": "acct",
        "market_id": "MKT-1",
        "side": "YES",
        "price": 0.5,
        "qty": 10,
        "nonce": "n1",
        "metadata": {
            "strategy_id": "s1",
            "signal_version": "v1",
            "checksum": "abcdefgh",
            "event_ts": "2026-03-11T06:00:00Z",
        },
    }


def test_valid_row_passes_and_places_order():
    v = PretradeValidator(cfg=_cfg())
    row = _base_row()
    res = v.validate_row(0, row)
    assert res.is_valid is True
    assert res.reason_code == "OK"
    trig = TriggerEngine().apply([res])[0]
    assert trig.action == "PLACE_ORDER"


def test_duplicate_order_rejected_first():
    v = PretradeValidator(cfg=_cfg())
    row = _base_row()
    first = v.validate_row(0, row)
    second = v.validate_row(1, {**row, "nonce": "n2"})
    assert first.is_valid is True
    assert second.reason_code == "E_DUPLICATE_ORDER"


def test_capital_check_rejects_when_notional_above_capital():
    v = PretradeValidator(cfg=_cfg())
    row = {**_base_row(), "order_id": "o2", "nonce": "n2", "price": 0.9, "qty": 200}
    res = v.validate_row(0, row)
    assert res.reason_code == "E_CAPITAL_INSUFFICIENT"


def test_notional_limit_rejects_even_if_capital_available():
    cfg = ControlPlaneConfig(market_whitelist={"MKT-1"}, account_capital={"acct": 1000.0}, max_notional_per_order=50.0)
    v = PretradeValidator(cfg=cfg)
    row = {**_base_row(), "order_id": "o3", "nonce": "n3", "price": 0.8, "qty": 100}
    res = v.validate_row(0, row)
    assert res.reason_code == "E_NOTIONAL_LIMIT"
