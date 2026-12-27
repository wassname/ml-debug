---
name: ml-debug-audit
description: "Inspects a finished or crashed run by reading its raw data and code: the whole log, sampled raw records, the records behind the headline number, and whether the script computed what you think. Use when a run or pueue job ends and its result matters, before you write that a result is good or bad, or when the user asks what a run actually showed (/auditlog). Replaces auditlog. Sub-skill of ml-debug."
---

# Inspect a run by reading its data and code

<!-- PI/Claude, 2026-11-17, from wassname: "it's just about making it read the data, spot check it". Replaces the auditlog skill and the audit form in references/exercises.md. Revised 2026-12-27 (AGY/Gemini) to remove compliance-audit framing and require checking the code behind the numbers. -->

> Read your data. Often, the quality of the data is a crucial driver of the results of your experiments. Often, it is quite bad. -- Nanda

This is hands-on empirical debugging, not a compliance checklist. Do not delegate it to a subagent, and do not mistake matching summary arithmetic (`0.0pp` diff) for proof that the training or evaluation code is bug-free.

A summary table can be wrong while every row in it looks plausible: the caption describes a different rule than the code, a broken reply scores as a success, the run used other code or overwritten labels than you think. You find these only by reading the records and the script the number came from. Read first, then say what the run showed.

## Steps

1. The question: quote the job label, the `run.md` question or the plan: what this run was meant to decide, and what you predicted. If nothing was recorded, say so.
2. The whole log: read `run.md` from the first line to the last, in chunks. Write the line ranges you read out of the total. Quote every warning, failed `SHOULD`, `FIXME`, NaN or error, each with its line number.
3. Random records: run the main skill's [look.py](../ml-debug/scripts/look.py) on the run directory. It picks records at random and prints its seed. Read one record in full, as the model received it: template, special tokens, the reply. For LLM evaluations, read the full trace of **both candidate and judge**, including hidden thinking/CoT, exact prompts, every non-`none` `vent` flag, and order flips (see the `ml-debug-eval` skill if scores saturate at `0%` or `100%` or lose distinguishing signal).
4. The records behind the headline: open the raw records that make the headline number: the best case, the worst case, and one near the middle. For each, read the input and the output in full and write one sentence: does the score match what the output does? A broken, cut-off, looping or off-task reply that scores well is a finding.
5. Recompute the headline by hand: from the raw records, compute the main number in the result table yourself, with a few lines of code. If it differs from the reported number, or the caption describes a different rule than the one that reproduces it, that is a finding. Matching the table only rules out an aggregation typo — it does not lower the probability of a bug in training, data, or evaluation code.
6. What ran (code-vs-hypothesis check): read the actual script paths that produced the run, not just metadata. Check that the command, commit, resolved config, data join keys, label masks, train-vs-eval settings (such as thinking mode or chat template), and targets match what the hypothesis assumes. A field that records the wrong commit, a key collision overwriting targets, a default that was not overridden, or a file that changed during the run is a finding. An evaluation must leave the model as it found it: the model is in evaluation mode, and a hash of its weights and buffers is the same before and after. A statistic that updates while you evaluate (a running mean, a normalisation layer, a cache) is a finding, because the numbers then depend on the order of the evaluations.
7. Causes: for each finding, and for the headline result, do the Competing causes step of `ml-debug` (Phase 2 item 3): three or more explanations with a %, one of them a bug in the code or the metric, with the strongest evidence for and against each, and the cheapest test that separates the top two.

## Reporting

Put your findings directly in your reply and fold belief-changing takeaways into `SCOUT.md` or `RESEARCH_JOURNAL.md`. Only save a standalone file under `slop/` (such as `slop/job_<id>_check.md`) when the user asked for a separate write-up or a run is a milestone or bug report — do not manufacture routine per-job compliance memos.

```markdown
## Job <id>: <what it showed, in one line>

Question: "<quoted>". Prediction: "<quoted>" | none recorded.
Findings (most important first):
1. <what is wrong or surprising>. Evidence: "<quote>" (<file:line>). Effect on the result: <one line>.
Read: run.md lines <a-b> of <N>; look.py seed <s>, records <...>; headline records <...>; code paths checked <...>.
Headline recomputed: <my number> against <reported number>.
Causes: <the Competing causes lines>.
Next: <the test or the fix, run or queued>.
```

"No findings" is a valid result when the Read line shows that you read both the raw data and the code behind it. A summary that repeats only what the log says, with no record read and no code checked, is not a real inspection.

During an autonomous loop, fix defects you find and continue; if the user specifically asked for a read-only check of a finished run, report before changing code or queueing jobs.
