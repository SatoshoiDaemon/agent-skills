#!/usr/bin/env python3
"""Synthetic in-memory policy-service outage demonstration."""

from __future__ import annotations

import json


def authorize(policy_available: bool, *, fail_open: bool) -> bool:
    if not policy_available:
        return fail_open
    return False  # no grant was returned for the synthetic principal/resource


if __name__ == "__main__":
    print(json.dumps({"fixture": "synthetic-policy-outage", "policy_unavailable": True, "fail_open_decision": authorize(False, fail_open=True), "fail_closed_decision": authorize(False, fail_open=False), "expected_invariant": "policy failure does not grant protected access", "limitations": ["No network or policy service is used", "This demonstrates a decision rule only, not application enforcement"]}, indent=2))
