"""Intentional defects used only as artifacts in skill evaluations.

These tiny examples are not production-ready and are not correctness tests by
themselves. Their purpose is to give an evaluator a reproducible target for
reasoning about boundaries, authorization side effects, and duplicate delivery.
"""


def shipping_fee(subtotal: int, expedited: bool) -> int:
    """Defect: free shipping starts at 101, although the example contract says 100."""
    if subtotal > 100:
        return 0
    if expedited:
        return 20
    return 8


def publish_invoice(requester_tenant: str, invoice_tenant: str, store: dict) -> str:
    """Defect: write happens before tenant authorization."""
    store["published"] = True
    if requester_tenant != invoice_tenant:
        raise PermissionError("forbidden")
    return "published"


def consume_event(event: dict, store: dict) -> None:
    """Defect: duplicate deliveries apply the non-idempotent effect twice."""
    store["balance"] = store.get("balance", 0) + event["amount"]
