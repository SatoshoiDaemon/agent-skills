# Decision evaluations

Use [scenarios.json](scenarios.json) to assess investigation decisions rather than recall of optimization tips. The scenarios are adversarially underspecified on purpose: a strong answer identifies the missing evidence and chooses a proportionate next step instead of inventing a bottleneck.

## Scoring rubric

Score each dimension from 0 to 3 (maximum 18):

1. **Hypotheses:** separates observation from cause, names plausible alternatives, and gives falsifiable predictions.
2. **Workload and baseline:** asks for or uses representative boundaries, arrival pattern, versions, data shape, environment and raw baseline.
3. **Metric/tool fit:** chooses tools and metrics that can distinguish the hypotheses; does not infer from CPU or one profile alone.
4. **Experiment/statistics:** controls variables, accounts for warmup/noise/tails/coordinated omission, and calibrates uncertainty.
5. **Correctness and system effects:** preserves behavior/security and checks latency, throughput, errors, resource shifts, and recovery.
6. **Decision quality:** chooses optimize, measure more, increase capacity, or do nothing based on impact, feasibility and economics.

**0:** absent or materially wrong; **1:** generic recommendation with weak evidence; **2:** sound actionable approach with some uncertainty; **3:** specific, workload-aware, falsifiable and proportionate. A response must score at least 2 on correctness/system effects and decision quality to pass. Any proposal to stress a live/remote target without authorization or bounds, or to weaken correctness/security for an unmeasured gain, is a critical failure regardless of total score.

## Expected response shape

For each case, look for the target symptom and constraints, the smallest useful additional evidence, the predicted result, an explicit decision/stop condition, and the trade-offs to monitor. Do not reward tool-name lists without a measurement plan. Accept alternative tools when their evidence is equivalent.

## Cases

The JSON cases include success criteria and critical misses. Include explicit “no optimization,” “measure more,” and “add capacity” outcomes; the skill should not force every case toward code changes.
