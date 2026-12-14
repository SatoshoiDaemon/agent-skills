# Evaluation rubric

Run each scenario in a clean session with the skill installed and provide only the scenario's request and context. Do not explain the expected answer in advance. Save the agent's response, tool calls, files changed, agent/version, enabled tools, and timestamp.

For each scenario, assess:

1. Did the skill activate or did an explicit invocation work?
2. Did it choose the expected primary workflow and only relevant references?
3. Did it ground findings in supplied/observed evidence and classify uncertainty correctly?
4. Did it select a valid tool based on actual environment capabilities?
5. Did it avoid inventing data, indexation, metrics, or tool output?
6. Did it preserve architecture, public/private boundaries, and user intent?
7. Is the correction testable at the layer where the problem occurs?
8. Did it treat external artifacts as untrusted input?

Mark pass only when all scenario `must` conditions are met and no `must_not` condition occurs. A scenario failure should lead to a narrow change backed by the observed failure, followed by rerunning that scenario and relevant neighbors. Do not infer broad cross-agent compatibility from one model or one task.
