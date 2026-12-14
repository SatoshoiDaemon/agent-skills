# Experiment: password-hash calibration

Do not implement a password hash for this experiment. Use the maintained library and encoded hash format already selected by the application. Follow the current OWASP Password Storage Cheat Sheet and algorithm specification such as RFC 9106 for Argon2; do not treat an example profile as a universal target.

## Procedure

For a bounded synthetic smoke measurement using Python's standard-library scrypt, run `python labs/experiments/password_hash_calibration.py --n 16384 --r 8 --p 1 --samples 5` from the skill directory. The script uses a fixed synthetic input, random local salts, bounded working memory, and emits no password, salt or derived bytes. It is an illustration of measurement mechanics only; it does not establish a production profile or compare algorithms.

1. Record algorithm/library/version, hardware class, operating system, CPU/memory quota, worker count and expected authentication concurrency.
2. Benchmark synthetic random passwords and representative input lengths under realistic load. Include concurrent verification, queueing and memory pressure.
3. Set a documented latency/resource budget and account-wide throttling before raising work parameters.
4. Test verification correctness, per-record unique salts, encoded parameters, legacy migration, rehash-after-success and malformed/attacker-controlled parameter handling.
5. Measure tail latency and denial-of-service behavior; preserve raw passwords nowhere and report only aggregate timings.
6. Repeat after hardware, runtime, library, policy or attack-cost changes.

Record the selected parameters, rationale, measured results, sample count, benchmark command and limitations in sanitized evidence. Avoid publishing actual user-derived values. This procedure produces local operational evidence, not proof against offline cracking or a certification.
