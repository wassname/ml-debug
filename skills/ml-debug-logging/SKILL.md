---
name: ml-debug-logging
description: "Write run.md logs, result tables, and SHOULD checks. One Markdown file per ML training or evaluation run, stating the question, each metric beside its expectation, and the result table in the last 40 lines. Use when writing or changing logging code, fixing unreadable tables or tails, writing SHOULD, TODO validate or FIXME statements, setting up loguru or tqdm, or logging LLM prompts and generations. Replaces token-efficient-logging. Sub-skill of ml-debug."
---

# The run log

<!-- CLAUDE (PI, Fable) with wassname, 2026-11-15. The practices are wassname's, from his logging skill; the wording and the examples are Claude's unless quoted. Example values are illustrative, not measurements. -->

The training script writes `run.md`. It is the log and the result page, so it must be valid
Markdown. Full example: [example_run.md](references/example_run.md).

- First lines: the question, the run it is compared with, and what resolves it; then `argv` and
  the resolved config as a `setting | value` table.
- One heading per stage, with the path from its parent: `## train -> step 0`.
- A blank line before and after every heading, table and code fence. A table with no blank line
  before it renders as plain text. Two blank lines before a stage heading.
- Metrics as a table decimated to 30 to 60 rows, not one line per step. Arrows on the headers
  (`↑`, `↓`). The best value in bold, baselines and floors in italics, one number per cell.
- Each diagnostic statement directly under the metric it interprets.
- One full demo per LLM-facing stage, as the model receives it: special tokens visible, not
  truncated. Use the same prompt at each evaluation, so that a change in behaviour is visible,
  and show the target or reference output beside the model output when one exists.
- Final 40 lines: status, the question again, the complete result table, a link to the raw
  records, the **just-in-time agent dashboard** (below), and the path of `run.md` as the last
  line. Nothing prints after it.
- Print the numbers that bear on the question. Do not print a conclusion that the script cannot
  check ("the method works"); the reader decides that from the numbers. Interpretation goes in
  the journal.
- Start the result with behaviour on the task. Leave out counts of work done (tests passed, rows
  processed) unless the count is the result.

## Just-in-time agent dashboard (top 10 and bottom 10 lines)

In long sessions, rules in `AGENTS.md` sit tens of thousands of tokens back and fade under context
crowding, while identical boilerplate footers trigger banner blindness. Put the right rule, in
place, in context, right where agents look (`head` and `tail` of stdout and `run.md`):

- **Top 10 lines:** the question, comparison target, resolved key hyperparameters, and any startup
  `WARN` (such as missing baselines or skipped checks).
- **Bottom 10–20 lines:** BLUF summary metrics with real denominators (`n_scored/n_total`), every
  run-specific `⚠️` anomaly that fired on *this* run (changing every run breaks banner blindness),
  the single skill or rule that governs *this* stage, and an explicit user-facing directive:
  `IMPORTANT: read <exact raw log/trace path> in full yourself, apply <skill/rule>, and report to the user in chat with 2-3 verbatim quotes (1 win, 1 failure/weird case), every ⚠️ anomaly above, and what changed in your belief.`
- Keep it authoritative, terse, and specific to the stage that just finished. Never print the same
  static reminder paragraph without live numbers and anomaly counts.

```markdown
| run | exact match↑ | answer loss↓ |
|:---|---:|---:|
| answer-only mask (this run) | **0.470** | 0.41 |
| *full-sequence loss (stored run)* | *0.445* | 0.48 |
| *base model (floor)* | *0.215* | 2.41 |
```

## Result tables

A result table answers one question. Its first columns hold the answer.
The rules below are the short form; the `markdown-tables` skill has the full rules and their reasons.

- Column order: the row's name, then the main score, then the inputs of that score, then
  configuration and counts, then `notes`. The name and the main score must be visible together.
- Sort rows by the main score, best first. One table per group of comparable rows.
- An arrow on every metric header, joined to its last word: `exact match↑`, `damage↓`.
- Bold the best cell of a column, unless more than half of the column ties. Italics for
  baselines, controls and floors.
- Always include the floor and the baseline. A number with nothing to compare it with has no
  meaning.
- One comparable number per numeric cell, right-aligned (never pack `a / b`, `a ± b`, `a (b%)`,
  or `a [c, d]` into one cell; put uncertainty or bounds in adjacent follow-up columns such as
  `score↑ | ±SE` or `score↑ | lo | hi`).
- Short headers in plain words. Define each unfamiliar term in one caption line under the table.
- Keep cell notes to short tags (≤4 words) in the final column; move full-sentence caveats or
  explanations below the table (never hide a score-changing caveat in an HTML comment).

## Sinks, progress and failure

- One message, written once. INFO goes to stdout and to `run.md`; DEBUG goes to `run.md` only.
  Keep stdout sparse: an agent reads it through `tail`.
- Plain Markdown in both: no emojis, level icons, ANSI colours or timestamp prefixes. Do not
  strip Unicode from model outputs or data.
- Open `run.md` before the work starts, and keep it when the run fails. On failure, print the
  failed stage and the error, link the full traceback, and exit with a nonzero status.
- Progress bars go to stderr, outside both sinks: ASCII `tqdm` with `mininterval=120` and
  `maxinterval=120`. Do not print one line per step.
- Close each stage with its elapsed time, and its peak GPU memory when relevant.
- Compose one section as one f-string. Build tables with
  `tabulate(rows, headers, tablefmt="pipe", disable_numparse=True)` (without `disable_numparse`,
  `tabulate` mangles commit hashes such as `3e41000` and pre-formatted values like `**+0.47**`).
  Put uncertainty in an adjacent `±SE` or `lo | hi` column rather than packing `±` into the score cell.

```python
import shlex
import sys
from loguru import logger

logger.remove()
logger.add(sys.stdout, level="INFO", format="{message}\n", colorize=False)
logger.add(run_dir / "run.md", level="DEBUG", format="{message}\n", colorize=False)

logger.info(f"# train: {name}\n\nQuestion: {question}\n\nargv: `{shlex.join(sys.argv)}`")
logger.debug(f"\n\n## train -> step {step}\n\n{table}\n\n{statement}")   # run.md only
```

## The raw records are the source of truth

- Write every prompt, reply, special token, judge input and error verbatim to an append-only
  JSONL file (or an Inspect `.eval` log). `run.md` is a compressed view of it.
- Every view links to its source with a path relative to the project root, with a line number
  where possible. A summary without a link removes the reader's means to check the data.
- Do not paraphrase an output in a way that changes its meaning. Do not omit a failed, truncated,
  incoherent, refusing or saturated output from a summary.
- When the user says "show me", reproduce the text. Do not describe it.

How much to show depends on the reader:

| where | reader | what to show |
|:--|:--|:--|
| `run.md` and stdout | someone who scans for what ran and what the result is | one full demo for each LLM stage; the result table in full; summaries elsewhere |
| chat | the user, who wants to look at the data | the full text when they say "show", "paste" or "let me see"; every variant, not one; reorder and highlight, but do not cut with "..." or reword |
| paper or post | a sceptical reader outside the project | a real excerpt, word for word, with the difference highlighted; cite the record |

When blocks are identical across variants, show the block once and say so.

## Diagnostic statements

A diagnostic statement is a prediction, written before the observation, placed beside the metric
it concerns. It makes a later mismatch visible and states what the mismatch would indicate. Full
rules and harmful examples: [diagnostic_statements.md](references/diagnostic_statements.md).

Models state expectations with more confidence than their record supports, and a later reader
debugs around a wrong `SHOULD`. So the default is `TODO validate:`.

| keyword | use it when | example |
|---|---|---|
| `SHOULD [basis]: ... ELSE ...` | The expectation follows from a mechanism, a derivation, a paper, or a run that validated it. Name the basis. | `SHOULD [mechanism: LoRA B is zero at initialisation]: step-0 score equals the base model's. ELSE the adapter path is not an identity.` |
| `TODO validate: ...` | Every other expectation. Add a credence if you have one. | `TODO validate (60%): exact match is higher with the answer-only mask; compare with job 37 at equal steps.` |
| `FIXME: ...` | A fault that was observed. | `FIXME: 14 of 200 held-out prompts are also in the training set.` |

- Predict a direction, an ordering, a relation to a control, or an invariant. Do not predict a
  number. `SHOULD: accuracy > 0.7` with no derivation is an invented threshold.
- Do not write the diagnosis for a violation unless the causal link has been validated. State what
  the violation distinguishes.
- After the run, mark each statement as held or violated in the lab report (the journal entry for the run), and state which
  belief changed.

## Read when needed

- [python_recipes.md](references/python_recipes.md): the resolved config table, stage headings, `tqdm`,
  failure handling, and a table that streams one row per step.
- [llm_traces.md](references/llm_traces.md): logging prompts, chosen and rejected examples, calibration and
  generations with their special tokens; red-team text; cropping many long generations for a page.
