# Statistical analysis of performance results

Performance measurements contain environmental and workload noise. Separate statistical evidence from practical importance and causal interpretation.

## Summaries and uncertainty

Latency is often skewed or multimodal; report percentiles and distributions rather than assuming a normal model. Report the sample count, median, mean only when useful, standard deviation when meaningful, and a confidence interval/effect size suited to the design. Use histogram sketches with enough precision for the target tail. A reported p99 based on 100 requests is essentially an extreme rank with very little tail evidence; collect enough observations to populate the tail and replicate across independent runs.

Confidence intervals quantify uncertainty under a model and sampling design; they do not fix bias, bad workload, coordinated omission, or correlated observations. A bootstrap resamples the observed units and assumes those units represent independent draws. If observations are paired, resample pairs. If measurements are autocorrelated, bootstrap independent run blocks or use a time-series method. Avoid treating every request in one run as an independent experiment.

Effect size describes magnitude (for example, absolute and relative median change or standardized mean difference). Statistical significance alone may mark a tiny gain as detectable but irrelevant. Define practical thresholds before seeing candidate results and account for resource or tail regressions.

## Outliers and repeated comparisons

Do not remove a slow result merely because it is inconvenient. Exclude only independently justified artifacts such as a known failed measurement process, state the rule, and report excluded counts. Otherwise retain tails or use robust summaries.

Running many variants, metrics, and stopping checks raises false discovery risk. Narrow primary metrics, use sequential designs with valid stopping rules or adjust multiple comparisons, and confirm promising changes on new runs. Randomize/alternate candidate order to reduce time-of-day, heating, and background drift.

## `perfkit compare` limits

The bundled comparator resamples each sample array independently to estimate a percentile interval for the median difference. It labels a result improved/regressed only when the interval clears a configurable practical threshold; otherwise it says inconclusive. This rule is a heuristic decision aid, not a formal equivalence test, and the default 2,000 bootstrap draws do not rescue small or dependent samples. It reports a standardized effect-size estimate but no p-value. Use a design-appropriate library for paired, blocked, sequential, or multi-metric analysis.

The tool's `latency` command flags very small samples for tail percentiles. For service SLOs, use consistent high-resolution histograms, correct bucket precision, and coordinated-omission-aware load generation. See [benchmarking](benchmarking.md) and [load testing](load-testing.md).
