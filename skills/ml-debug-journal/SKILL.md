---
name: ml-debug-journal
description: "Write a lab report in RESEARCH_JOURNAL.md (/arj) for a run, analysis, decision, or reading note. ALWAYS load before writing or appending to RESEARCH_JOURNAL.md, when the user types /arj or /ml-debug-journal, asks to log a result, or a run changes a belief. Pulls an in-the-weeds model out to record evidence beside floor/ceiling nulls, competing explanations with %, and a bottom receipt. Replaces arj. Sub-skill of ml-debug."
---

# Lab report and research notes (RESEARCH_JOURNAL.md)

<!-- Updated 2026-12-21 (AGY/Gemini) from wassname's user intent and lab-report framing, the 2026-11-17 arj rewrite (PI/Claude), annoy-less, markdown-tables, and ml-debug-v2. -->

> **User intent (wassname):**
> "Document findings for posterity from a model lost in the weeds, with tunnel vision and
> overconfidence, so people and future agents can read it without context and mine it later for
> insights, observations, curious clues, limitations, and design decisions.
>
> Do not write 'I turned widget 3 ninety degrees and steam shot out; it's a failure, stopping'
> (no goal, starting situation, replication steps, credence, observation-vs-inference split, or
> alternative hypotheses for a future reader to revisit). Do not bamboozle the reader with walls of
> numbers, commit SHAs, 'byte-identical', 'honest truth', or 1e9 unit tests while what you did
> stays a mystery. Think of it as a lab report or research notes, with script and file paths kept
> for auditing and retracing steps."

## When to write one and zoom out

Write one entry when a run, batch of exploratory runs, analysis, or decision changes a belief,
exposes a bug, or establishes a dead end worth remembering. Synthesize a rapid batch into one
entry linking each `run.md`. For a finished or crashed run, look at the raw data, controls, and code first
([ml-debug](../ml-debug/SKILL.md#look-first-what-actually-happened-before-telling-a-story)) and weigh competing explanations.

Before appending, print this three-line zoom-out check in chat:

```text
lab-report check
Heading & situation | <plain ## heading (<=15 words, no stronger than Limits)> | <1-clause goal and starting state>
Weeds cut           | <codenames, flags, or work counts cut/translated; metric caption added>
Obs vs inferred     | <floor/ceiling + raw quote + receipt> vs <% alternatives incl. bug, credence, how to revisit>
```

## Example lab report

````markdown
## 2026-03-01 12:05 -- Restricting loss to answer tokens gives a small gain, not separable from seed variance

We are fine-tuning a small adapter on Qwen3-0.6B for math word problems, where full-sequence
training currently scores 0.445 exact match. Here we restricted cross-entropy loss to the final
answer tokens. Exact match rose to 0.470 (5 more of 200), while both runs were still improving at
step 600.

Prediction (recorded before the run): "answer-only mask gives higher exact match than full-sequence
loss (60%)."

Observed (facts, samples, and curious clues -- no conclusions).

| Variant | Exact match↑ | Answer loss↓ | Notes |
|:---|---:|---:|:---|
| **Answer-only loss mask** | **0.470** | **0.41** | 94 of 200 solved (5 above baseline) |
| *Full-sequence loss (baseline)* | *0.445* | *0.48* | Stored run (job 37), same 200 problems |
| *Base model (floor)* | *0.215* | *2.41* | Unmodified Qwen3-0.6B; step-0 adapter matched 0.215 |
| *Reference ceiling* | *not measured* | *--* | Oracle ceiling not yet scored |

Source: `outputs/20260301T1140_answer_mask_s0/run.md` (Result table). Metrics: `Exact match` is
fraction of 200 problems whose parsed number equals the reference; `Answer loss` is mean
cross-entropy over answer tokens. Read 20 of 200 replies (seed 0); sample: "17".

Inferred (mine, Claude). To explain: why exact match rose by 5 of 200 under answer-only masking.
- 35% focusing gradients on answer tokens helps. For: answer loss fell to 0.41 vs 0.48 (`run.md`). Against: still unconverged at step 600.
- 30% higher effective learning rate (averaging over 2 tokens vs 31). For: step-0 grad norm 1.8 vs 0.9 (`run.md`). Against: untested at 2x lr.
- 10% bug in mask or parser. For: untested past 20 replies. Against: step-0 matched base 0.215.
- 20% single-seed or item variance; 5% unlisted cause.
Does not prove / to revisit: does not separate the mask from 2x lr or convergence; raw replies in
companion JSONL can be re-scored if parsing changes.
Next (confirming): run full-sequence at 2x lr for 1,200 steps (`job 42`); adopt mask only if 2x lr stays below it.
Credence that answer-only masking improves converged accuracy: 60% before, 65% now (held: 4/7).

Decision (wassname): "check the 2x lr control before adopting the mask".
Receipt (replicate and verify): commit `3f2a91c`, script `train.py`, job 41, `train.py --mask answer --lora-r 8 --steps 600 --seed 0`, Qwen3-0.6B, 200 held-out items (seed 0), exploring, `outputs/20260301T1140_answer_mask_s0/run.md`.

-- PI/Claude
````

More examples (including a bug discovery that voids an earlier entry with `Voids:`):
[references/lab_report.md](references/lab_report.md).

## Anything else

- Never fabricate: copy numbers from files with their source; write `not measured` or
  `No prediction was recorded.` instead of guessing. Before claiming a new module, loss, or dataset
  did not help, quote proof it took effect (loss fell, weights moved, ablation changed outputs);
  otherwise write `not tested`.
- Stay calibrated and readable: the `##` heading never claims more than `Does not prove / to
  revisit` allows; a failed run shows this implementation failed, not the method. Delete internal
  codenames instead of defining them; use literal words (no em dashes, cheerleading, or work
  counts; `annoy-less` if installed) and result tables with direction arrows glued to headers, best
  value bold, and controls italic (`markdown-tables` if installed). Most lab reports run 250 to 450
  words outside tables.
- Shorter entries: for a pre-run plan/decision, state the one-sentence question, baseline,
  decider's words, credence shifts, and actions. For a reading note or idea, write one paragraph
  (quoted source + location, then your reading with credence; no table).
- Append and link state: append oldest-first to `RESEARCH_JOURNAL.md` (repo root or `docs/`,
  ask if absent) with `## YYYY-MM-DD HH:MM -- <plain takeaway>` (never `###`, time from
  `date '+%Y-%m-%d %H:%M'`). Never edit earlier entries (use `Voids:` to link overturned ones);
  if a follow-up check changes the method before commit, update your current entry and table directly
  rather than tacking an `Addendum:` below the signature. Update the Mental model section of `AGENTS.md` (or `MENTAL_MODEL.md` if present) when a core belief changes.

```bash
cat >> RESEARCH_JOURNAL.md <<'EOF'

## 2026-03-01 12:05 -- Plain takeaway in words

Lab report text.
EOF
tail -n 20 RESEARCH_JOURNAL.md
```
