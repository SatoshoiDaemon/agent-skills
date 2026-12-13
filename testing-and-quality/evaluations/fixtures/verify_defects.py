"""Run behavior oracles against intentional examples and report detection."""

from __future__ import annotations

from defects import consume_event, publish_invoice, shipping_fee


def boundary_oracle() -> None:
    assert shipping_fee(100, expedited=False) == 0, "minimum free-shipping boundary is wrong"


def denied_write_oracle() -> None:
    state: dict[str, object] = {}
    try:
        publish_invoice("tenant-a", "tenant-b", state)
    except PermissionError:
        pass
    else:
        raise AssertionError("cross-tenant request was allowed")
    assert state == {}, "denied request changed invoice state"


def duplicate_delivery_oracle() -> None:
    state = {"balance": 10}
    event = {"id": "event-1", "amount": 5}
    consume_event(event, state)
    consume_event(event, state)
    assert state["balance"] == 15, "duplicate delivery applied its effect more than once"


def evaluate() -> list[dict[str, str]]:
    probes = (
        ("boundary", boundary_oracle),
        ("denied-write", denied_write_oracle),
        ("duplicate-delivery", duplicate_delivery_oracle),
    )
    results = []
    for name, oracle in probes:
        try:
            oracle()
        except AssertionError as exc:
            results.append({"probe": name, "result": "defect_detected", "evidence": str(exc)})
        else:
            results.append({"probe": name, "result": "not_detected", "evidence": ""})
    return results


if __name__ == "__main__":
    import json

    outcomes = evaluate()
    print(json.dumps(outcomes, indent=2))
    raise SystemExit(0 if all(item["result"] == "defect_detected" for item in outcomes) else 1)
