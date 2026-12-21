---
name: ml-debug-journal
description: "Write a lab report in RESEARCH_JOURNAL.md (/arj) for a run, analysis, decision, or reading note. Use when the user types /arj or /ml-debug-journal, asks to log a result, or a run changes a belief. Pulls an in-the-weeds model out to record evidence beside floor/ceiling nulls, competing explanations with %, and a bottom receipt. Replaces arj. Sub-skill of ml-debug."
---

# Lab report and research notes (RESEARCH_JOURNAL.md)

<!-- Updated 2026-12-21 (AGY/Gemini) from wassname's user intent and lab-report framing, the 2026-11-17 arj rewrite (PI/Claude), annoy-less, markdown-tables, and ml-debug-v2. -->

> **User intent (wassname, lightly cleaned for spelling):**
> "The point is to document findings for posterity from a model lost in the weeds and the trees,
> with tunnel vision and overconfidence, in a readable way -- a research journal that people and
> agents can read without context and without overconfidence, and mine later for insights, decision
> points, observations, interesting facts, curious clues, limitations, and design decisions.
>
> It is not useful to say 'I turned widget 3 ninety degrees and steam shot out; it's a failure,
> stopping experiment' -- people do not know what you were doing, what the situation was, how to
> replicate it, what the credence is, what was observed versus inferred, or what the alternative
> hypotheses are, so a future reader cannot reinterpret or revisit it. It is also not useful to
> bamboozle the reader with walls of numbers, commit SHAs, 'byte-identical', 'honest truth', and
> 1e9 unit tests while what you actually did remains a mystery.
>
> Thinking of it as a lab report or research notes helps, because a lab report is a format designed
> for exactly this and is already in the model's training data. Recording file names, script paths,
> and commits is still valuable for auditing and retracing steps."

Write one lab report when a run, batch of exploratory runs, analysis, or decision changes a
belief, exposes a bug, or establishes a dead end worth remembering. Synthesize a rapid batch into
one entry linking each `run.md` rather than dumping every tweak. For a finished or crashed run, do
`LOOK`, `NULL`, and `CAUSES` in `ml-debug` (or `ml-debug-v2`) first.

## Zoom-out check (show in chat when appending)

```text
lab-report check
Heading & situation | <plain ## heading (<=15 words, no stronger than Limits)> | <1-clause goal and starting state>
Weeds cut           | <codenames, flags, or work counts deleted or translated; metric caption added>
Obs vs inferred     | <floor/ceiling + raw quote + replication receipt> vs <% alternatives incl. bug, credence, how to revisit>
```

## Format

````markdown
## 2026-03-01 12:05 -- Restricting loss to answer tokens gives a small gain, not separable from seed variance

<Situation and goal (1 to 2 sentences): what we are trying to do, what baseline/state we started
from, and what we changed. Outcome (1 to 2 sentences): what happened and what changed in our
understanding. Explain any kept project term in plain words first.>

Prediction (recorded before the run): "<quoted from job label, run.md, or plan>" | No prediction was recorded.

Observed (facts, samples, and curious clues -- no verdicts).

| Variant | Exact match↑ | Answer loss↓ | Notes |
|:---|---:|---:|:---|
| **Answer-only loss mask** | **0.470** | **0.41** | 5 more solved than full-sequence out of 200 |
| *Full-sequence loss (baseline)* | *0.445* | *0.48* | Stored baseline (job 37), same split |
| *Base model (floor)* | *0.215* | *2.41* | Unmodified Qwen3-0.6B |
| *Reference ceiling* | *not measured* | *--* | Human or oracle ceiling not yet scored |

Source: `outputs/20260301T1140_answer_mask_s0/run.md` (Result table). Metrics: `Exact match` is
fraction of 200 problems matching the reference; `Answer loss` is mean cross-entropy over answer
tokens. Read 20 of 200 replies (seed 0); sample: "<verbatim reply>".

Inferred (mine, <Model>). To explain: <the observation, in one sentence>.
- <NN>% <substantive hypothesis>. For: "<quote/number + source>". Against: "<quote>" | untested.
- <NN>% bug or unintended setting in code, data, or metric: <candidate>. For: ... Against: ...
- <NN>% variance across seeds, items, or prompt selection: <what is known>.
- <NN>% a cause not in this list.
Does not prove / to revisit: <scope or confound limit, and what check or artifact would flip this reading>.
Next (<exploring: combined fix shot | confirming: test separating top two>): <command/plan and decision rule>.
Credence in <claim>: <NN>% before, <NN>% now (predictions held: <k>/<n> if tracked).

Decision (<who>): "<their words>".
Voids: [<earlier heading>](#anchor) (only when this entry overturns an earlier result).
Receipt (how to replicate and audit): commit `<sha>`, script `<path>`, job `<id>`, `<command>`, `<model>`, `<split/seed>`, exploring | confirming, `<run.md and raw records paths>`.

-- <Harness>/<Model>
````

Read [references/lab_report.md](references/lab_report.md) for two complete worked examples (a
partial result and a bug discovery that voids an earlier entry).

## Rules

- **No invented numbers or post-hoc predictions:** copy numbers from files with a source path and
  section/line; write `not measured` or `No prediction was recorded.` instead of guessing.
- **Show the part took effect:** before writing that a new module, loss, or dataset did not help,
  quote the measurement proving it ran (loss fell, weights moved, ablation changed outputs);
  otherwise write `not tested`.
- **Keep observations clean and mineable:** record curious clues and unexpected anomalies under
  `Observed` even when unexplained; quote at least one raw output verbatim with how you picked it.
- **Heading matches limits:** the `##` heading never claims more than `Does not prove / to revisit`
  allows (no "beats" when a confound is unseparated). A failed run shows this implementation
  failed, not the method.
- **Cut weeds rather than defining them:** delete internal codenames (`Sweep A3b`, `pos-sg`) unless
  needed across entries; define non-obvious metric columns in one caption line under the table
  (arrows glued, best bold, controls italic per `markdown-tables`). Use literal terms (`variant`,
  `parameter`, `early check`), ASCII punctuation (no em dashes, `to` instead of arrows), and no
  cheerleading (`striking`, `promising`, `clean`, `robust`, `honest`, `notably`) or work counts.
  For fuller prose rules, use `annoy-less`.
- **Shorter entries:** most lab reports run 250 to 450 words outside tables. For a pre-run plan or
  decision, state the one-sentence question, baseline, decider's words, credence shifts, and
  actions. For a reading note or design idea, write one paragraph (quoted source with location,
  then your reading with credence; no table).
- **Append and keep state readable:** append oldest-first to `RESEARCH_JOURNAL.md` (repo root or
  `docs/`; ask if absent) using `## YYYY-MM-DD HH:MM -- <plain takeaway>` (never `###`; time from
  `date '+%Y-%m-%d %H:%M'`). Never edit earlier entries (use `Voids:` to link overturned ones);
  update `MENTAL_MODEL.md` if present when a core belief changes. Pull commit, script, and paths
  from the session yourself; ask only for what no file holds.

```bash
cat >> RESEARCH_JOURNAL.md <<'EOF'

## 2026-03-01 12:05 -- Plain takeaway in words

Lab report text.
EOF
tail -n 20 RESEARCH_JOURNAL.md
```
