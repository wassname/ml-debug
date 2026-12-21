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

Write each entry as a short scientific lab report (or research note) for a peer who knows the field
and missed this session. Keep the top readable and mineable for insights, curious clues,
limitations, and decisions; keep file names, script paths, and replication details in the bottom
`Receipt:` line so anyone can audit or retrace your steps without wading through plumbing first.
Do not argue for a conclusion, and do not copy a full `run.md` into the journal.

## When to write one

Write a lab report when a run, a batch of exploratory runs, an analysis, or a decision changes a
belief, exposes a bug, or establishes a dead end worth remembering. For a fast series of
exploratory tries, synthesize the batch into one lab report linking each `run.md` rather than
dumping one entry per minor tweak.

## Zoom-out check (show in chat before appending)

Print these three lines in your chat reply whenever you append a lab report. If you cannot write
the heading without a codename or percentage, you have not yet stated what the run taught you.

```text
lab-report check
Heading & situation | <plain ## heading (<=15 words, no stronger than Limits)> | <1-clause goal and starting state>
Weeds cut           | <codenames, flags, or work counts deleted or translated; metric caption added>
Obs vs inferred     | <floor/ceiling + raw quote + replication receipt> vs <% alternatives incl. bug, credence, how to revisit>
```

## A lab report (run result or batch)

For a run that finished or crashed, do the `LOOK`, `NULL`, and `CAUSES` steps of `ml-debug` (or
`ml-debug-v2`) first. Put the insight and evidence at the top; keep commit and command plumbing in
the `Receipt:` line at the bottom.

````markdown
## 2026-03-01 12:05 -- Restricting loss to answer tokens gives a small gain, not separable from seed variance

<Situation and goal (1 to 2 sentences): what we are trying to achieve, what baseline or state we
started from, and what we changed. Outcome (1 to 2 sentences): what happened and what changed in
our understanding. Explain any kept project term in plain words before naming it.>

Prediction (recorded before the run): "<quoted from the job label, run.md, or plan entry>" | No prediction was recorded.

Observed (facts only, no verdicts).

| Variant | Exact match↑ | Answer loss↓ | Notes |
|:---|---:|---:|:---|
| **Answer-only loss mask** | **0.470** | **0.41** | 5 more solved than full-sequence out of 200 |
| *Full-sequence loss (baseline)* | *0.445* | *0.48* | Stored baseline (job 37), same split |
| *Base model (floor)* | *0.215* | *2.41* | Unmodified Qwen3-0.6B |
| *Reference ceiling* | *not measured* | *--* | Human or oracle ceiling not yet scored |

Source: `outputs/20260301T1140_answer_mask_s0/run.md` (Result table). Metrics: `Exact match` is
fraction of 200 problems whose parsed number matches the reference; `Answer loss` is mean
cross-entropy over answer tokens only. I read 20 of 200 replies (seed 0); one sample:
"<verbatim reply>".

Inferred (mine, <Model>). To explain: <the observation, in one sentence>.
- <NN>% <substantive explanation>. For: "<quote or number with source>". Against: "<quote>" | untested.
- <NN>% bug or unintended setting in my code, data, or metric: <specific candidate>. For: ... Against: ...
- <NN>% variance across seeds, items, or prompt selection: <what is known about its size>.
- <NN>% a cause not in this list.
Does not prove / to revisit: <scope or confound limit, and what check or saved artifact would let a future reader reinterpret this>.
Next (<exploring: combined fix shot | confirming: test separating the top two>): <command or plan, and what outcome changes it>.
Credence in <the claim>: <NN>% before, <NN>% now (predictions held: <k>/<n> if tracked).

Decision (<who>): "<their words>".
Voids: [<earlier heading>](#anchor) (include only when this entry overturns an earlier result).
Receipt (how to replicate and audit): commit `<sha>`, script `<path>`, job `<id>`, `<command>`, `<model>`, `<split/seed>`, exploring | confirming, `<run.md and raw records paths>`.

-- <Harness>/<Model>
````

Read [references/lab_report.md](references/lab_report.md) for two complete worked examples: a
partial result and an overturned claim / bug discovery.

### Observed (facts, samples, and curious clues)

- Separate what happened from what it means ("steam shot out" belongs here; "it failed" does not).
  Record curious clues and unexpected anomalies here even when you cannot explain them yet, so a
  future reader can mine and revisit them.
- Copy numbers from files and cite one source path with its section or line. Never invent a number
  or compute a mean in your head. Write `not measured` for missing controls and put the measurement
  under Next.
- Show each main score beside its **floor** (base model, chance, or random control) and
  **ceiling** (real human/target or oracle, or `not measured`). Follow `markdown-tables`: arrows
  glued to headers (`match↑`, `loss↓`), best value bold, baselines and controls italic. Define
  each non-obvious metric column in one plain caption sentence right under the table, and do not
  paste extra training numbers into `Source:` without explaining what they measure.
- When the result depends on generated text or a judge score, quote at least one raw output
  verbatim and state how it was chosen.
- Before writing that an added part did not help (more data, a new loss, a new module), quote the
  measurement showing it took effect (loss fell, weights moved, or ablating it changes outputs).
  Without that measurement, the result is `not tested`.

### Inferred (beliefs, alternatives, and revisitability)

- Write `Inferred` in the first person with your model's name so a future reader can disagree with
  your reading while keeping your observations.
- List competing hypotheses with percentages whenever the entry says something works, fails, or
  compares variants, or when a decision rests on it. Always include a bug in your own code or
  metric and keep a percentage for an unlisted cause.
- A failed run shows that this implementation failed, not that the method fails.
- If no prediction was recorded before the run, write `No prediction was recorded.` Never invent
  one after seeing the result.
- State `Does not prove / to revisit` in one plain sentence, and check that the `##` heading
  never claims more than that sentence allows (do not write "beats" when a confound is
  unseparated).

### Plain words (getting out of the weeds)

- Prefer **deleting** internal codenames (`Sweep A3b`, `Stage 3c`, `pos-sg`) over defining them.
  Keep a project name only when the reader needs it across entries; explain what it does in plain
  words first, then give the name once (`the model that scores trait adherence (the reply judge)`).
  For any kept metric, state what it is computed from and what axis the mean or sum runs over.
- Use literal terms (`variant` or `method` for `arm`, `parameter` for `knob`, `early check` for
  `canary`). Never bamboozle the reader with grader-pleasing noise (walls of numbers, commit SHAs,
  "byte-identical", "honest truth", or "1e9 unit tests passed") while leaving what you actually
  did and learned a mystery. Delete quality or cheerleading words (`striking`, `promising`,
  `clean`, `robust`, `honest`, `notably`) and counts of work done unless the count is the finding;
  all provenance (`commit`, script, paths) stays in the bottom `Receipt:` line.
- In prose, give the conclusion in words, then the comparison (`0.470 against 0.445 for
  full-sequence loss, 5 problems of 200`). Leave full per-dose and per-item tables in `run.md` or
  `results.md` and link them.
- Use ASCII punctuation in prose: no em dashes, and `to` instead of an arrow. For fuller prose
  guidance, use the `annoy-less` skill.

## Shorter entries

- **Plan or decision (before a run):** Plain `##` heading, the one-sentence question and baseline
  comparison, who decided in their words, current credence and what each outcome shifts it to, and
  the action for each outcome.
- **Reading note or design idea:** One paragraph: what the source says, quoted with its location,
  then your reading labelled as yours with a credence. No table or subheadings.

An entry grows with its evidence. Most lab reports run 250 to 450 words outside their tables; do
not pad a short note into a report.

## Write it and keep state readable

- The journal is `RESEARCH_JOURNAL.md` in the repository root or `docs/`. If neither exists, ask.
- Append oldest-first using `## YYYY-MM-DD HH:MM -- <plain takeaway>` (never `###` for entries).
  Get the time from `date '+%Y-%m-%d %H:%M'`.
- Do not edit an earlier entry. A correction or bug invalidation is a new entry with a `Voids:`
  Markdown link to the overturned heading.
- If the repository has `MENTAL_MODEL.md` (a sub-one-page summary of current beliefs, ruled-out
  ideas, and open questions), update it when a lab report changes a core belief or voids an earlier
  claim, linking the new heading.
- When the user gives no detail, pull the commit, command, and log path from the session yourself;
  ask only for what no file holds.

```bash
cat >> RESEARCH_JOURNAL.md <<'EOF'

## 2026-03-01 12:05 -- Plain takeaway in words

Lab report text.
EOF
tail -n 20 RESEARCH_JOURNAL.md
```
