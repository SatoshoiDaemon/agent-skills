# Local application-security labs

All examples use synthetic names, inert placeholders and local JSON fixtures. They do not start a server, contact an external host, or contain a usable credential. Do not expose a vulnerable lab on a public interface or point active scanners at a third-party system.

## Authorization and tenant isolation

From the skill directory:

```bash
PYTHONPATH=scripts python -m appsec authorization analyze --input examples/authorization-policy.safe.json
PYTHONPATH=scripts python -m appsec authorization analyze --input examples/authorization-policy.insecure.json
```

The safe fixture should match its declared positive/negative policy oracles. The insecure fixture deliberately grants any action/resource across tenants; the analyzer emits candidates and an oracle mismatch. This is evidence only about the fixture, not a real application.

## Gate states

```bash
python labs/experiments/gate_states_demo.py
```

The experiment refreshes assessment/evidence times in memory, then evaluates the local synthetic PASS, FAIL, and INCOMPLETE fixtures without modifying them. The fail fixture records a verified cross-tenant violation in synthetic evidence. The incomplete fixture lacks essential evidence. Static assessment JSON files have deliberately bounded evidence validity and can become stale; running them directly after expiry correctly returns INCOMPLETE. A valid `EXCEPTION` state is generated in unit tests with dates relative to the local clock so it does not become a stale permanent exception example.

## Browser, crypto and tool output

```bash
PYTHONPATH=scripts python -m appsec cookies check --input examples/cookie-policy.secure.json
PYTHONPATH=scripts python -m appsec headers check --input examples/security-headers.browser.json
PYTHONPATH=scripts python -m appsec crypto validate --input examples/crypto-config.synthetic.json
PYTHONPATH=scripts python -m appsec secrets scan --path examples/secret-scan.synthetic.txt
PYTHONPATH=scripts python -m appsec sarif normalize --input examples/sarif.untrusted.json
```

Secret and SARIF fixtures include inert synthetic values. Tests confirm the scanner and SARIF normalizer do not print values, original messages or embedded instructions.

## Concurrency and partial failure

Run `python labs/experiments/concurrency_demo.py` and `python labs/experiments/authorization_failure_demo.py`. These programs are isolated in-memory demonstrations of a one-time redemption race and fail-open behavior. They do not contact a database, policy service or network. Their simplified outputs are not evidence about any production application.

## Password-hash calibration

Run `python labs/experiments/password_hash_calibration.py --n 16384 --r 8 --p 1 --samples 5` for a bounded local scrypt timing experiment with synthetic input. Output contains timing and parameter metadata, not the synthetic input, salt or derived bytes. The defaults are laboratory examples, not production recommendations; follow `experiments/password-hash-calibration.md` for workload/concurrency measurements using the application's maintained library.
