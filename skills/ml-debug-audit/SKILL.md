---
name: ml-debug-audit
description: "Spot-check a finished or crashed run yourself by reading its raw data and code, pulling on clues, updating your mental model, and checking what the result means for the goal. Use when a run or pueue job ends and its result matters, before claiming a result is good or bad, or when the user asks what a run actually showed (/auditlog). Sub-skill of ml-debug."
---

# Spot-check a run by reading its data and code

<!-- PI/Claude, 2026-11-17, from wassname: "it's just about making it read the data, spot check it". Revised 2026-12-27 (AGY/Gemini) to replace compliance-audit paperwork with hands-on spot-checking, clue-following, and mental-model updates. -->

> Read your data. Often, the quality of the data is a crucial driver of the results of your experiments. Often, it is quite bad. -- Nanda

This is hands-on lab debugging, not a compliance checklist. Look at the raw records and your own code yourself — do not delegate it to a subagent, and do not mistake matching a table's arithmetic (`0.0pp` diff) for proof that the experiment is bug-free.

A summary table can look completely reasonable while hiding a broken reply scored as a win, a caption that disagrees with the code, or a key bug overwriting half the targets. Read first, follow any clue that feels off, then say what the run actually taught you.

## What to look at

1. **The question & expectation:** Recall what this run was meant to settle and what you expected beforehand (from the job label, `run.md`, or `SCOUT.md`; if nothing was written down, say so).
2. **The full `run.md`:** Read it start to finish (not just `tail`) and pull out any warnings, failed `SHOULD` checks, `FIXME`s, NaNs, or errors.
3. **Random raw records:** Run [look.py](../ml-debug/scripts/look.py) on the run directory (or sample at random with a printed seed) and read at least one example in full as the model saw it — template, special tokens, hidden thinking/CoT, reply, and for LLM evals both candidate and judge traces, non-`none` `vent` flags, and order flips (`ml-debug-eval` if scores saturate or lose signal).
4. **The examples behind the headline:** Read a top-scoring case, a worst/broken case, and a middle case in full. Ask plainly: *does the score match what the text actually does?* A looping, cut-off, or off-task reply with a high score is a real clue.
5. **Check the ruler (hand recompute):** Recompute the main table number in a few lines of Python from the raw records to be sure the aggregation and caption match. Remember: exact agreement only rules out an aggregation typo — it never clears bugs upstream in data, training, or evaluation.
6. **Read the code that produced it:** Open the actual script paths (not just metadata). Verify that commit, config overrides, data join keys, label masks, train-vs-eval settings (such as thinking mode or chat template), targets, and eval-mode invariance (`model.eval()`, weights/buffers unchanged across evaluation) actually match what your mental model assumes.
7. **Follow the clues & update your mental model:** For any surprise or finding — and for the headline result — weigh competing explanations summing to 100% (including a code/metric bug and `Unknown`, with evidence *For* and *Against*), state how this updates and simplifies your mental model, and say what it means for the real goal.

## How to share what you found

Talk like a researcher sharing lab findings, not an auditor filing a receipt. Put the takeaways directly in your reply and fold belief updates into `SCOUT.md` or `RESEARCH_JOURNAL.md`. Only save a standalone note under `slop/` when the user asked for one or a run is a major milestone or bug write-up.

Cover plainly:
- **What this run showed** (one line, plus the question/prediction it tested).
- **Clues & findings** (most surprising or consequential first, with verbatim raw quotes and `file:line`, and how each affects the result — or `"no issues found"` if you read the raw examples and code and everything held together).
- **Mental model update & what it means for the goal** (what you thought before, what changed or simplified, competing explanations with `%`).
- **Next move** (the fix, follow-up clue to chase, or next experiment).

During an autonomous loop, fix bugs you find and keep moving; if the user specifically asked for a read-only look at a finished run, report before changing code or queueing jobs.
