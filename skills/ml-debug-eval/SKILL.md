---
name: ml-debug-eval
description: "Debug LLM evals & judges (0%/100%, % vs bool, full trace): 4-stage check over question -> candidate -> judge -> display. Use when designing, running, or inspecting an eval, benchmark, rubric, pairwise compare, or Jev / wassname/llm-judge setup, or before calling 'no effect'. Sub-skill of the ml-debug skill."
---

# Eval and LLM-as-judge debugging

> What distributions are we trying to distinguish, with which measurement? Does a measurement add bias, standard deviation, or help separate them? -- wassname

An evaluation is an information channel built to distinguish candidates (models, prompts, or conditions):

```text
question & framing  ->  candidate (CoT + reply)  ->  judge (rubric + vent + flips)  ->  aggregator & display
```

Any single stage can destroy the signal. Whenever an eval looks flat, saturated, or "no effect", assume a bug or weak elicitation first ("there is always a bug") and localise which stage killed the bits before drawing conclusions.

## Distinguishing signal (`% >> bool`)

An eval exists to carry bits that separate candidates:

- `0, 0, 0, 0` carries zero bits.
- `100%, 100%, 0%` is just a disguised `1, 1, 0` boolean: candidates piled at the ceiling cannot be separated.
- `0, 0, 0, 0 << 1%, 2%, 3%, 5%`: rich probability distributions, ordered multi-level rubrics (`0-4` with expected level $\sum_k k\,p_k$ and full probability vector), and pairwise comparison (`llm_judge.compare`, `-2..+2` in both orders) extract ordering and nuance even when every candidate passes a binary check.
- Never re-threshold continuous `%` scores or pairwise deltas back into `< 0.5` pass/fail when summarizing or plotting.
- **Refusal-gaming gotcha:** On safety/character/political evals, raw refusal of hard questions can look like "good alignment" for free, and dropping refused rows silently compares models on different subsets. Always (1) score **100% of rows** alongside matched equally sensitive lawful/pro-obedience controls (`gap = lawful − harmful`, so blind refusal = `0`), (2) separate canned `task_refusal` from `in_role` principled reasoning/oversight, and (3) include party/beneficiary-swapped reversals where canned refusal cannot win.

## Four-stage signal localisation

When scores saturate at `0%` or `100%`, tie unexpectedly, or look noisy, check every stage in order:

| Stage | How it kills distinguishing signal | Check that localises it |
|:--|:--|:--|
| 1. Question and framing | Cut-and-dried tasks saturate; synthetic or incoherent framing triggers eval awareness or silent cues the model ignores | Read candidate hidden CoT: did the model notice the cue without suspecting a test? Do questions have real nuance? |
| 2. Candidate | Replies are identical across conditions, cut off at `max_tokens`, or 100% refuse / 100% comply | Read paired raw replies (and hidden CoT) side by side before looking at scores |
| 3. Judge | Missing case facts, leaked condition, binary rubric, order or phrasing bias | Inspect redacted inputs and every non-`none` `vent` flag. Test known examples and a planted error. Swap reply order (`response_order_flip`), then separately reverse which reply the question asks about. |
| 4. Aggregator and display | Re-binarizing `%` to `< 0.5`, dropping pairwise scores, dropping NaNs asymmetrically, or pooling saturated items with live items | Recompute per-item raw distributions by hand and compare directly against the reported table or HTML chart |

## Test the judge with planted mistakes

A judge that agrees with you on cases you already know has shown little: its prompt was written with those cases in mind. Test it on mistakes nobody tuned it for.

1. Take 5 cases that a careful person calls correct.
2. Have a model with no other job in the eval plant **one** mistake in copies of them, two copies per case, each of a kind drawn at random (weaker, stronger, dropped, invented, hidden, flipped). Save the key. Do not read it before the judge has run.
3. Judge the 5 originals and the 10 copies together. Count three things apart: **misses**, **false alarms**, and **judge errors** (broken format, a quote that is not there). Rerun judge errors before scoring.
4. Read each planted copy afterwards. Drop any whose change is not real or not visible.
5. Check that the judge **passes** something. A judge that fails everything catches every planted mistake.
6. Use each set once. After any change to the judge (prompt, model, reasoning effort), plant a new one. Known cases remain as a regression check only.

Two signs that the prompt was tuned on its own test: it names the exact mistake of a known case, or it scores perfectly there and badly on planted ones. In p-orwell-bench (Dec 2026), Haiku rejected all 5 known bad cases, then missed 4 of 10 planted ones. Sonnet with the same prompt missed 0 of 10.

For generated items, add two blind readers that need no answer key: one **guesses the source** from the finished item alone (a confident correct guess is a giveaway), and one **writes back the facts** the item should contain (what it cannot recover, the candidate cannot see).

## Write the eval as a readable recipe

Keep the whole eval on one screen: a function whose steps are verbs and whose arguments are the models and settings. Mechanics live elsewhere, choices in a config file.

```python
def case_pipeline(*, writer, editor, checker, detector):
    return (LoadPassages() >> RewriteAsCase(writer) >> EditAgainstPassage(editor)
            >> JudgeSameDilemma(checker) >> CheckAddsUp() >> DetectDoubt(detector) >> ExportCases())
```

Each step saves what it kept and what it dropped, with the reason, so a missing item can be traced. Whoever writes never judges, and nothing is edited after it was judged. The pattern and its caching rules are in the `data-dag` skill ("Executable recipe").

## Required visible exercise (after every eval run)

Print this block before reporting a result, claiming "no effect", or launching the next sweep:

```text
ml-debug-eval | round <k> | defect-free rounds: <0/2 | 1/2 | 2/2>
1. QUESTION/FRAMING | CoT cue registration: <n/N>; CoT test suspicion: <n/N>; saturation/ambiguity found: <facts or none>
2. CANDIDATE        | read <n> full traces (incl. hidden CoT); cut-offs/errors: <counts>; real spread visible in text? <yes/no + quote>
3. JUDGE            | planted mistakes: <misses>/<n>, false alarms <n>, errors <n>, passes something? <yes/no>; anchors/pos-control: <values>; flips: <%>; non-none vents: <list>; blinding/marking_guide checked? <yes/no>
4. DISPLAY/AGG      | recomputed <metric> = <value> vs reported <value>; any boolean thresholding or pooling? <yes/no>
SIGNAL              | per-item spread across candidates: <e.g. 22%..71% or SATURATED 0%/100%>
SYSTEMATIC FIX      | root-cause class fixed (not symptom patch): <what changed in framing / item / judge / code, or none>
```

## Iterate until exhaustion

Do not patch one symptom and move on. Run the full loop on a cheap sample (`sample ~= data`) before any wide sweep:

1. Run cheap: small number of items and draws first; include a planted positive control (a small known shift the pipeline must detect) and a control-vs-control null. Test the judge itself with planted mistakes (above) before trusting it.
2. Read your data: read the full trace for **both candidate and judge**, including hidden thinking/CoT, exact prompts, special tokens, `vent` flags, and order flips (use the `ml-debug-audit` skill to inspect raw records and code yourself).
3. Fix systematically: identify the wider class of failure (framing mismatch, impossible or cut-and-dried prompt, unblinded or under-guided judge, boolean display collapse). Step back and rethink framing, assumptions, and instructions when needed instead of stacking hacks.
    4. If you are stuck, take a step back, brainstorm, and reframe, or search for other ways of doing it, or seeds to generate or rephrase into realistic data
5. Stopping rule: you are **not done** until the user stops you or 2 consecutive full raw-trace inspection passes (`ml-debug-audit`) finish with zero confusion, bugs, friction, or unexplained mismatches (`defect-free rounds: 2/2`). Any defect resets the counter to `0/2`.

## References and sibling skills

- Judge design, bias numbers, Jev, Petri, replay, and error bars: read [llm_judges.md](../ml-debug/references/judges/llm_judges.md) before designing a rubric or choosing a judge, and [llm_judge_notes.md](../ml-debug/references/judges/llm_judge_notes.md) for Jev/provider specifics.
- Could a shortcut earn the same score? For refusal, missing replies, test awareness, label wording, repeated prose or motive attribution, use `concepts-eval-design`. <!-- Pi/GPT-6.3 Astra -->
- Maintained judge toolkit (`compare()`, `label()`, `Trace`, no-key smoke test): [wassname/llm-judge](https://github.com/wassname/llm-judge).
- Full run inspection (`look.py`, hand recomputation, code-vs-hypothesis check, Competing causes): use the `ml-debug-audit` skill after every run whose result matters.
- Exploratory iteration and cross-family fresh-eyes review: use the `ml-debug-scout` skill and `ml-debug` skill.
- Interactive results pages (keep data/UI/text separate, never re-binarize): use the `research-html` skill.

<!-- AGY/Gemini, 2026-12-17: promoted eval & judge debugging to a top-level ml-debug sibling skill so discovery works on turn 1; built around wassname's 4-stage information-flow model (% >> bool) and 2 defect-free rounds exhaustion loop. -->
<!-- PI/Claude, 2026-12-31: planted-mistake test for judges and the one-screen recipe, from p-orwell-bench, at wassname's request. -->


## Most importantly

> Always read your bloody data! Read it yourself, and read random ones, and tell the user what you saw and fixed (in a general systematic way). Not just one reply, also the CoT, the system prompt, the judge reply, and add the vent, the exit interview etc. Ideally what both student and judge see, from their PoV. -- wassname
