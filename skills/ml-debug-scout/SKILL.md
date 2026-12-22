---
name: ml-debug-scout
description: "Default workflow for iterative ML research and experiment loops before a working method exists: fast end-to-end exploratory runs (10m-2h, strongly preferring ~10m informative runs even with noisier evals), manual raw-output debugging, and deferring extra seeds, sweeps, and ablations until a method works. Use for most ML research goals, open-ended method searches, and overnight autonomous runs."
---

# Find a working method

1. [Clarify](#clarify) the goal and budget. Ask questions that could change the experiment. Show a mock result and revise it until the user agrees it would count as success.
2. **While** a promising attempt fits the remaining budget:
   1. [Brainstorm](#brainstorm) methods that could produce the approved result. Choose the most promising one.
   2. Write one named training script with the evaluation, examples, probes and diagnostic metrics inside it. Use [ml-debug-logging](../ml-debug-logging/SKILL.md) to write `run.md`; do not launch separate checks. Smoke-test the script in the foreground first (usually on a fast GPU if there is room, or CPU) before queuing a real run.
   3. **While** this method has a promising attempt within budget:
      1. Choose the run size: **10 minutes to 2 hours**, including evaluation. Strongly prefer 10 minutes if a subset or simpler formulation still informs the next decision, even if noisier. Two hours allows up to 12 shorter attempts, each informed by the last. Go longer only if you expect more progress.
      2. Record predictions beside their metrics: `SHOULD [basis]:` or `TODO validate:`. **If** the design is new or materially changed and the run is expensive, [Review](#review) the design before launch. For a cheap run, just run it.
      3. Run the script. Read actual outputs before scores. Update your beliefs against the predictions.
      4. **If** the result appears to meet the goal, [Review](#review) the evidence with a fresh subagent from another model family. If the evidence holds, [Report](#report) the result beside the mock-up, check with the user, and **return**.
      5. Otherwise, [diagnose](../ml-debug/SKILL.md#phase-1-blind-evidence-ledger) the failure by manually reading raw outputs, logs, and code with your strongest judgement, instead of writing extra tests, audits, or paperwork. Fix plausible causes together and retry. **If** no promising fix remains, **break** and return to brainstorming. Leave single-change comparisons, extra seeds, sweeps and ablations until a method works.
3. [Report](#report) what the evidence shows and why no useful attempt fits the remaining budget.

For run selection, see [Bayesian experimental design](../ml-debug/references/research/research_taste.md#bayesian-experimental-design).

## Appendix: how to do each step

### Clarify

Even if the goal seems clear, ask questions whose answers could change the experiment. Show one real input, its current output, and a mock result. Ask: “Would this count as success? What’s missing?” Revise until the user agrees. A grilling skill can help choose the questions. In an active `pi-goals` plan, use its Ready step; otherwise get approval in chat. If a mock result is already approved or the user is AFK, quote the approved target and proceed without pausing.

### Brainstorm

For an independent perspective, use an oracle skill if available or give fresh subagents from different model families the same short brief: goal, constraints, observations and contrary evidence. Ask what they would try and why. Withhold your preferred answer and the other replies. If readers misunderstand the task or merely echo your framing, correct the brief and ask fresh readers within budget. Agreement alone isn't a fault. Use your project context to check their ideas and decide; don't count votes.

### Review

Use a fresh subagent from another model family. Give it the approved goal and mock-up, not your conclusion. Before an expensive run, give it the proposed training script and evaluation: “Could this run produce the requested result? What else could look like success?” Before reporting success, even on a cheap run, give a new reviewer the script, `run.md` and raw evaluation outputs: “What do these examples establish against the mock-up? What do they fail to show?” Check objections against the records and fix material problems before claiming success. If no cross-family review is available, label the result unreviewed.

### Report

Catch up a tired reader in one page or less (use `annoy-less` if available). Remind the user what they wanted and show what the model actually did beside the approved mock-up. Say which examples you evaluated, what they establish and what remains unknown. Link the full `run.md` for detail; the reader shouldn't need it to answer your question.

<!-- Drafted by PI/OpenAI from wassname's research loop. -->
