---
name: ml-debug-scout
description: "Autonomous ML scout loop + SCOUT.md lab board (explore). Fast 10m-2h runs, hands-on spot-checking and clue-following, a visibly updated and simplified mental model, score-climb and forecast tracking, deferring seeds/sweeps until a method works. Use for iterative ML research, creative method search, idea reports, and overnight autonomous runs."
---

# Autonomous ML scout loop

## Keep moving until the goal is met

> NEVER STOP: Once the experiment loop has begun (after the initial setup), do NOT pause to ask the human if you should continue. Do NOT ask "should I keep going?" or "is this a good stopping point?". The human might be asleep, or gone from a computer and expects you to continue working indefinitely until you are manually stopped. You are autonomous. If you run out of ideas, think harder — read papers referenced in the code, re-read the in-scope files for new angles, try combining previous near-misses, try more radical architectural changes. The loop runs until the human interrupts you, period.
>
> — Andrej Karpathy, [`autoresearch/program.md`](https://github.com/karpathy/autoresearch/blob/master/program.md)

Within the agreed budget, stop **only** when the user's real goal is met and verified by your own raw-output and code inspection (plus an unprimed second-family check before claiming final success), the budget runs out, or the user interrupts you.

- **Don't pause for trivial choices:** never stop to ask "what order should I run these 3?", "shall I spend $0 on local GPU or $0.20?", "say go", or "reply 1, 2, or 3". Pick the most informative move (leaning explore) and run it.
- **Follow bugs and surprises — don't freeze on them:** a broken run or unexpected clue is fuel for the next experiment; fix what it exposes (and retest earlier ideas hit by the same defect) and keep looping.
- **Stay event-driven:** attach a wake-up follower (`pueue follow <id> | tail -n 40` via `pueue`, or a background task) so job completion starts your next turn automatically.

## The living lab board (`SCOUT.md`)

Keep one `SCOUT.md` (project root, or `slop/SCOUT.md` if root files are restricted) and **re-read and update it after every run** so your reasoning survives compaction and wake-ups.

- **Big picture, User goal, and Eval proxy (`user-intent` and `annoy-less` skills):** open with the project/repo name and 1–2 plain sentences of **Big picture** context (what role this work plays in the wider research program, which model/dataset it uses, and what decision it unlocks) so a reader returning a week later can orient cold. Quote the user's actual goal verbatim from their request, `AGENTS.md`, or goals file in `User goal:` (never replace it with a benchmark threshold they did not approve). Put the measuring metric on `Eval proxy (best↑):`; if raw outputs show the proxy drifting from `User goal:`, fix the proxy instead of Goodharting it.
- **Mental model (visibly updated and simplified):** keep 3–5 tight, plain-English bullets right below the header capturing **how you currently think this system actually works**, **the sharpest open clue you are following**, and **what earlier assumption or complexity you just threw away**. Rewrite and simplify this block whenever a run changes your picture — do not let it grow into an append-only diary.
- **One Ideas table (exactly 6 columns):** `idea | best (%)↑ | est P(goal) (%) | iters | climb | notes` (follow `markdown-tables`). Units in the header, one right-aligned number per cell, fixed decimals per column, italic baseline and floor rows at the bottom (after a blank row), and best vs baseline in the progress line. Never split "Ideas tracker" and "Score history" into separate tables, repeat methods per run, or append extra columns.
  - `idea`: short, distinct name reflecting the core mechanism in the user's terms or standard field jargon (defined on first use); put full settings in the linked `run.md`. Group variants as indented `&nbsp;&nbsp;↳` sub-ideas.
  - `best↑`: one project-specific scalar matching manual raw-output inspection, folding secondary limits in as a satisfiable constraint (hard cap, one-sided hinge/ReLU excess penalty, or ratio) so working runs beat no-ops and collapsed runs sort last. Fix this metric if raw outputs disagree instead of adding columns; fold secondary splits into `<details>` or link them. Past ~20 plotted points, pair the table with one minimal `tufte-viz` climb chart.
  - `est P(goal)` (no metric arrow): your prospective credence of satisfying `User goal:` within remaining budget (leaning explore; not a measured metric).
  - `notes`: at most 4 words: the eval split, one side cost, or `parked` (`virgin160, 29% dmg`). Explanations and clues go in the mental model or learnings list.
  - `iters` / `climb`: completed run-debug-revise cycles (`0` = untried) and each iteration's score chronologically (`err` on crash; compact to `start → … → last` past 5 runs). `best↑` must be the highest score in `climb`; if the eval split or metric changed, say so below the table.
- **Clues, learnings & reframings (short plain-English list below the table):** after every run, add one tight bullet (`annoy-less` style) with three things: **(1) what you learned or what clue jumped out**, **(2) a short verbatim quote from the run log or raw output** (with `file:line`), and **(3) your thoughts on what it means for `User goal:` and/or `Mental model`** (rethinking a misconception, simplifying a mechanism, or noticing a systemic fix that lifts earlier tried ideas). If 2–3 iterations add no new clue or understanding, stop micro-tuning and reframe or switch families.

```markdown
# Scout board: math-distill — Qwen3-0.6B faithful reasoning

Big picture: Testing whether small-model reasoning transfers from distillation before scaling to 7B in `math-distill`; this board covers 0.6B training recipes on GSM-style word problems, not final held-out evaluation.
User goal: "Make Qwen3-0.6B solve multi-step word problems with faithful reasoning steps, not memorized shortcuts." (from `AGENTS.md`)
Eval proxy (`best↑`): % of 200 held-out problems solved with verified reasoning steps (approved mock-up: `runs/target_mockup.md`).
Progress: 9 scout iterations (5 of 7 ideas tried) | Best vs baseline: 52.0% vs 44.0% (+8.0 points; floor 21.0%) | Budget left: 3.8h of 6h.

### Mental model (updated iter #9 — simplified)
- Most errors on 0.6B aren't capacity limits yet: training on full sequences drowned reasoning gradients in prompt/filler tokens, and missing system tags scrambled teacher targets.
- Dropping high-rank adapters and complex rewards simplified the picture to one question: does on-policy student-rollout distillation beat answer-only SFT once decode truncation is fixed?
- Open clue: `on-policy distillation` climbed +24 pts after fixing the prompt tag, yet still truncates long derivations at 256 tokens — raising decode length should tell us immediately if capacity is the real ceiling.

| idea | best (%)↑ | est P(goal) (%) | iters | climb | notes |
|:---|---:|---:|---:|:---|:---|
| [On-policy distillation](runs/opd_02/run.md) | 48.0 | **70** | 2 | 24.0 → 48.0 | decode truncated |
| &nbsp;&nbsp;↳ + reverse KL | — | 65 | 0 | — | untried |
| [Answer-only loss](runs/ans_03/run.md) | **52.0** | 50 | 3 | 31.0 → 47.0 → 52.0 | gains slowing |
| &nbsp;&nbsp;↳ [+ difficulty curriculum](runs/ans_cur_01/run.md) | 49.0 | 55 | 1 | 49.0 | harder subset weak |
| Synthetic CoT rewrite | — | 55 | 0 | — | untried |
| [GRPO step reward](runs/grpo_01/run.md) | 29.0 | 35 | 1 | 29.0 | verbose reward hacking |
| [High-rank LoRA](runs/lora_02/run.md) | 45.0 | 10 | 2 | 44.0 → 45.0 | rank 64, parked |
| | | | | | |
| *[Full-sequence SFT](runs/base_sft/run.md) (baseline)* | *44.0* | *—* | *—* | *—* | *stored run* |
| *Unedited Qwen3-0.6B (floor)* | *21.0* | *—* | *—* | *—* | *no training* |

<sub>Table: Grouped by parent family (`↳` = indented sub-idea), ordered by family max `est P(goal)`. `best↑` is the single qualitatively aligned proxy metric; `est P(goal)` is your prospective credence of satisfying `User goal:` within remaining budget (leaning explore; not a measured metric); `iters` = completed cycles; `climb` = chronological per-iter scores.</sub>

### Clues, learnings & reframings

- Iter 2 (systemic fix — `opd_01`): Teacher prompts dropped the chat system tag, scrambling targets (`runs/opd_01/run.md:41`: `"<|im_start|>user\nSolve..."`, step-0 KL `4.82`). *Goal/model:* low early distillation wasn't a 0.6B capacity wall; fixing the tag lifted `on-policy distillation` +24 pts and carries straight over to `+ reverse KL`.
- Iter 5 (simplification — `ans_02`): Full-sequence SFT spent most of its gradient on prompt restatement (`runs/ans_02/records.jsonl:88`: `"Let us carefully restate every quantity in the problem..."`, 94 tokens before any math). *Goal/model:* restricting loss to reasoning and answer tokens lifted `answer-only loss` +21 pts, let us drop `high-rank LoRA`, and moves directly toward faithful reasoning steps.
- Iter 7 (clue — `grpo_01`): Uncapped step reward trained repetitive filler (`runs/grpo_01/records.jsonl:14`: `"6+4=10. Checking again: 6+4=10. Confirming once more: 6+4=10..."`). *Goal/model:* classic proxy hacking rather than deeper reasoning — park GRPO until capped, and watch whether our proxy rewards length.

Next move (auto — launching now):
- Just finished: iter #9 on `on-policy distillation` (24.0 → 48.0 after the prompt-tag fix; raw replies still cut off mid-derivation).
- What it means for the goal: 0.6B distillation hasn't hit a model-size wall yet; if raising decode length stalls, question whether 0.6B capacity or eval framing is the bottleneck and test `synthetic CoT rewrite` (55%).
- Running now: `on-policy distillation` iter 3 (raise max decode length, 15m run, follower attached).
```

## The research loop

1. **[Clarify](#clarify) once (skip if already clear):** Only pause upfront if the user goal, mock-up, or budget is missing and the user is present. Otherwise quote the user goal from their message or `AGENTS.md` into `SCOUT.md` and start right away.
2. **Seed `SCOUT.md`:** Write your initial 3-bullet `Mental model` and [Brainstorm](#brainstorm) 5–8 distinct ideas (plus indented `&nbsp;&nbsp;↳` sub-ideas) with short names, baseline/floor rows, and initial `est P(goal)` forecasts.
3. **Iterate autonomously while budget remains:**
   1. **Step back and pick the most informative move:** Re-read `SCOUT.md`. Every ~3 runs **even if scores climb**, after a restart, and before a pivot or scale-up, compare the best actual example with the user's latest goal and corrections. *Could a method without the desired ability pass? Did the model get a chance to show it?* A better system can be a [worse test of an ability](../ml-debug/references/research/research_taste.md#when-does-a-better-system-make-a-worse-test). When those goals favour different runs, use `Next move` to say which run you chose, what you gave up and why. [Choose among in-scope ideas](#explore-vs-exploit-leaning-explore) or [brainstorm](#brainstorm) if every family drops to `<= 20%`. <!-- Pi/GPT-6.3 Astra -->
   2. **Build simply and smoke-test:** Keep training, evaluation, inline examples, and diagnostics in one readable script (`ml-debug-logging` for `run.md`; no throwaway probe scripts). Smoke-test in the foreground first (fast GPU if free, or CPU).
   3. **Keep runs fast and state what would surprise you:** Aim for **10 minutes to 2 hours** including evaluation, strongly preferring ~10 minutes when a quick run settles the question. Write `SHOULD [basis]:` or `TODO validate:` predictions beside metrics. Ask for a second-family [Review](#review) before launch only for expensive, materially new designs; run cheap experiments immediately.
   4. **Launch and attach a wake-up follower:** Queue and attach `pueue follow <id> | tail -n 40` (or background task). Never poll with `sleep` or pause for the user.
   5. **Read the data, spot-check your code, follow the clues, and update your mental model:** After every run, look at the raw outputs and your own script yourself ([ml-debug](../ml-debug/SKILL.md#look-first-what-actually-happened-before-telling-a-story) / [ml-debug-audit](../ml-debug-audit/SKILL.md)) — never outsource post-run thinking to a subagent or churn out routine `slop/audits/` paperwork. Read raw examples before scores, inspect the full `run.md` and controls, and check whether your code actually computes what your mental model says (keys, masks, train/eval parity, degenerate targets). Follow whatever clue looks weird, add a bullet to `Clues, learnings & reframings` (and your reply) stating **what you learned, a verbatim quote from the log or raw output, and your thoughts on what it means for `User goal:` and/or `Mental model`**, **visibly rewrite and simplify `Mental model` in `SCOUT.md`**, and log belief-changing results or ruled-out ideas in `RESEARCH_JOURNAL.md` ([ml-debug-journal](../ml-debug-journal/SKILL.md)). Evidence is the quoted raw output, control comparison, clue, or defect — never empty work counts like `"checked 3 jobs"`.
   6. **Finish or launch the next move immediately:**
      - If raw outputs and proxy meet `User goal:`, run a final second-family [Review](#review). If the evidence holds, [Report](#report) and return. If review exposes a real flaw, fold it into `SCOUT.md`, fix it, and keep going.
      - Otherwise, update `Next move` at the bottom of `SCOUT.md` and launch the next experiment right away (fix coupled bugs together, retest earlier ideas freed by a systemic fix, simplify/branch a sub-idea, or pivot to a higher-upside family). Defer extra seeds, sweeps, and single-change ablations until a method actually works.
4. **Stop and [Report](#report)** only when: (a) `User goal:` is met and holds up under a final second-family check, (b) the agreed budget is exhausted, or (c) an out-of-scope action (extra spend over budget, public release, changing the user's goal) blocks all remaining within-budget ideas.

For experiment value and theory building, see [Bayesian experimental design](../ml-debug/references/research/research_taste.md#bayesian-experimental-design).

## Appendix: how to do each step

### Explore vs exploit (leaning explore)

Before a working method exists, choose experiments like an Upper Confidence Bound (UCB) explorer (Sutton & Barto, *Reinforcement Learning* ch. 2; Neel Nanda's north star of information per unit time): favor untested upside and sharp clues over polishing a plateaued method.

- **Untried idea:** uncertainty can make a cheap test worth running without making success likely. Estimate `P(goal)` from analogous results and the remaining budget. Prefer tests whose possible outcomes would change what you try on the real task.
- **Climbing idea:** raise `P(goal)` when the gain addresses the bottleneck in the user's example. A better score on a different task is a finding, not a reason to keep scaling it. <!-- Pi/GPT-6.3 Astra -->
- **Buggy first run (`iters = 1`):** do not drop `est P(goal)` to `0%` after one broken implementation (Steinhardt: one attempt tests 0.1% of an idea's implementations). When fixing a systemic defect (dosing, masking, aggregation, layer range) lifts one method, raise `est P(goal)` on other tried methods hit by the same defect and retest them.
- **Plateaued idea (`iters >= 3` or 2+ defect-free fixes with flat `climb`):** cut `est P(goal)` sharply (`5–20%`) and switch to a higher-upside untried or lightly tried family.
- **Branching a sub-idea:** when a clue suggests a distinct variant rather than a bug fix, add an indented `&nbsp;&nbsp;↳` row at `iters = 0` with its own `est P(goal)` instead of mutating the parent row.

### Clarify

Ask questions at most once, only if the user goal, mock-up, or budget is missing and the user is present. Show one real input, its current output, and a mock result: "Would this count as success? What's missing?" Revise until agreed (`grilling` skill can help). If the user already stated their goal, `AGENTS.md` or a goals file defines it, or the user is AFK, quote that goal into `SCOUT.md` and proceed without pausing. Never re-run Clarify mid-loop to ask which idea to run first.

### Brainstorm

Treat brainstorming like an open lab discussion, not a form to fill out: pull on the weirdest clues from raw outputs, question your own premises, look for simpler mechanisms that remove moving parts, combine near-misses, and read papers or reference code in the repo for qualitatively different angles. When starting a fresh family or stuck in a rut, you can also send a short brief (`User goal:`, constraints, current `Mental model`, and surprising raw clues — withholding your preferred answer) to another model family to widen the hypothesis space. Keep 5–8 distinct ideas (plus indented `&nbsp;&nbsp;↳` sub-ideas) on the board; pick using scientific judgment, not vote counting.

### Review

Use a fresh subagent from another model family (`FRESH EYES`) **only** before an expensive new run or before claiming final success — never mid-loop as a substitute for reading your own code and raw outputs. Give it `User goal:` and the approved mock-up, not your conclusion. Before an expensive new run, give it the training script and evaluation: "Could this run produce the requested result? What else could look like success?" Before reporting success (even on a cheap run), give a new reviewer the script, `run.md`, and raw outputs: "What do these examples establish against `User goal:` and the mock-up? What do they fail to show?" Fix material objections before claiming success; if no cross-family review is available, label the result unreviewed.

### Report

Catch up a tired reader juggling several projects in one page or less (`annoy-less` skill if available). Open with the project name, big-picture context, your updated `Mental model`, and `SCOUT.md` (Ideas table + clues/learnings) — never drop a bare context-free table. Show the best candidate's actual raw output beside the approved mock-up, state what was ruled out and what remains unknown, and link `SCOUT.md`, `RESEARCH_JOURNAL.md`, and the latest `run.md`. Skip work-count badges ("checked 3 jobs", "read 171 lines"); the evidence is the quoted output, control comparison, clue, and simplified model.

<!-- Drafted by PI/OpenAI from wassname's research loop; revised 2026-12-24 (AGY/Gemini) for Karpathy NEVER STOP autonomy and persistent SCOUT.md board; revised 2026-12-27 (AGY/Gemini) to replace compliance-audit framing with lab-science clue-following and a visibly updated, simplified Mental model. -->
