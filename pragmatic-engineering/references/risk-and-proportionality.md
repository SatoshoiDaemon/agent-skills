# Risk and proportionality

Evaluate the mechanism and context of a risk, not only its label. This is a qualitative decision aid; do not manufacture numerical precision where reliable data do not exist.

## Risk dimensions

Consider the dimensions that can change the decision:

- **Severity:** harm if the event occurs.
- **Likelihood and evidence:** plausible mechanism, observed frequency, and uncertainty.
- **Exposure:** whether the affected asset or operation is reachable in this context.
- **Blast radius:** scope of affected users, data, systems, or tasks.
- **Reversibility and recovery cost:** how easily the action or harm can be undone.
- **Detectability:** whether failure or harm will be noticed promptly.
- **Existing controls:** prevention, access limits, backups, monitoring, or rollback.
- **Mitigation cost:** implementation, operation, maintenance, and side effects.

Do not mechanically multiply ordinal scores. Explain the facts that drive the decision and the uncertainty that remains.

## Scale the response

- **Low consequence, reversible, detectable:** use the simplest adequate check, then proceed or run a bounded experiment.
- **Material impact or broad exposure:** verify the assumptions that affect the outcome; consider staged rollout, backup, monitoring, or rollback when useful.
- **High consequence, hard to reverse, or difficult to detect:** demand stronger evidence for prerequisites, reduce blast radius, and use an explicit checkpoint where required by authorization or policy.
- **Plausible catastrophic, legal, privacy, safety, security, or integrity harm:** address the concrete mechanism even if likelihood is low; pause the affected action if an essential safeguard or authorization is unresolved.

These are prompts, not universal process gates. Scale work to the operation: a read-only query, local reversible edit, production migration, and destructive deletion do not warrant identical investigation.

## Risk questions

1. What can fail, through what mechanism, and what evidence supports that path?
2. Is the affected resource exposed to that mechanism in this task?
3. What is the worst credible impact and recovery path? What is the likely impact?
4. Which controls already reduce likelihood, exposure, or impact?
5. Is the proposed mitigation effective, and does it create new failure modes or maintenance cost?
6. Can a smaller or reversible step preserve the objective while limiting harm?
7. Which remaining uncertainty is worth paying to resolve?

Do not treat zero residual risk as a realistic universal requirement. Do not treat low probability as a reason to ignore catastrophic, irreversible, or legally material harm. Do not turn generalized legal or licensing concern into a conclusion: identify the actual operation and applicable jurisdiction/terms, consult authoritative sources when material, distinguish confirmed obligations from uncertainty, and avoid treating lack of evidence of prohibition as universal legal approval.

Keep authorization independent from technical capability. Do not use a privileged capability to bypass an explicit separation-of-duties rule. If a security control is real and applicable, preserve it and investigate safe, authorized alternatives.
