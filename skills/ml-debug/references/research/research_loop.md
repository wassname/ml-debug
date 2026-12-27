# Long research loops

Read for runs of an hour or more, a novel method, or an agent working overnight. The steps in
[SKILL.md](../../SKILL.md) come first. Exercises (ex A to J) are in [exercises.md](exercises.md).

Contents: choosing experiments, turning evidence into a decision, how ML debugging differs and how
agents fail, what to keep in the repo (`train.py`, `run.md`, `MENTAL_MODEL.md`), language.

## The toolkit

The practices that this file assumes are in three places: repository setup in
[ml-debug-setup](../../../ml-debug-setup/SKILL.md), the run log in [ml-debug-logging](../../../ml-debug-logging/SKILL.md),
and the run-time practices (order of work, timing pilot, job label, lab report) in
[running.md](running.md).

> Before you run anything, write down what you expect to happen and why. **Then design the
> experiment so that the opposite result would also have been visible if it were true.** A clean
> answer to a question designed only to confirm your initial expectation is worth less than a
> messy, honest answer to a question you set up fairly.
> -- CS 2881 AI Safety, Homework Zero, Fall 2026 (Barak et al.), [course page](https://boazbk.github.io/mltheoryseminar/hw0-2026/) ([cache](../../../../docs/sources/excerpts/cs2881_hw0_2026.md))

## Two modes: exploring and confirming

> Don't just run more seeds. In blue-sky research we need to try multiple things at once, and only
> go back and do the baseline or multiple seeds once it's working and our setup is clear. And we
> need fast iterations (smoke test under 3 minutes, run under 30 minutes) even if this means a
> small noisy dev eval. - wassname, 2026-11-15 (spelling corrected)

In exploring mode: do not run 3 seeds, do not run an ablation, and do not rerun the baseline,
until the method works on an evaluation that you have checked. The order of work is in
[running.md](running.md#order-of-work-in-exploring-mode).

| | exploring: no variant has shown the target effect | confirming: a variant shows it and the setup is fixed |
|---|---|---|
| one run | the complete candidate method, several changes together, each new component instrumented | one change against a matched baseline |
| size | aim for ten minutes including real evaluation; use a subset if outcomes would change the next decision | the sample size that the claim requires |
| baseline | use a stored comparison or log a reference row inside the candidate run | rerun beside the candidate |
| seeds, sweeps, ablations | none | yes ([sweeps.md](sweeps.md)) |
| evidence read | per-component diagnostics and sampled outputs first; the headline metric is weak evidence at this sample size | the headline metric with its interval |
| ends with | a variant that shows the target effect, or an identified cause of failure | a claim with its uncertainty |

Agents tend to apply the confirming column in both modes: matched baselines, additional seeds and a
larger evaluation before any variant has shown the effect. The compute then measures non-working
variants with high precision. In the exploring mode, the safeguard against discarding a method on
one high-variance metric is the per-component diagnostics and the sampled outputs, not additional
seeds.
<!-- CLAUDE (PI, Fable): from a session where I reran a known baseline and asked for a larger
evaluation before the first model had trained. The table is my wording of wassname's rule above
and of "Choose experiments" below; the last paragraph is my reading. -->

## Choose experiments that improve the mental model

Use this skill before choosing research runs, architecture changes, sweeps, ablations, or probes,
not only after failures. Research alternates between exploration and testing explanations.
Observations can precede theory: when you do not know which variables matter, use a small real
experiment to discover behaviour rather than invent a confident hypothesis.

Your mental model includes plausible mechanisms, confidence in them (priors), and their predicted
observations. Choose runs by the useful model updates their possible outcomes would support,
relative to GPU time and elapsed time. Include promising architecture changes; do not restrict
the search to optimiser settings. Use rough judgments, not invented information-gain scores.

Before a working base exists, select attempts with [ml-debug-scout](../../../ml-debug-scout/SKILL.md). If a probe would distinguish two explanations, log it inside an attempt that could also deliver the requested behavior. Do not schedule separate probes, sweeps or ablations.
<!-- PI/OpenAI: exploratory run selection follows scout. -->

A speculative ("Hail Mary") run can be worth its cost even with low confidence of success.
Use the real run to collect inline probes, sanity checks, and examples at several stages, so
failure still reveals where the mental model diverges from observed behaviour. Several promising
changes can be tried together; distinguish learning about the combination from attributing an
effect to one change. Judge the run by useful learning as well as task improvement.
<!-- PI/OpenAI: wassname's clarification that instrumented speculative runs can be valuable. -->

Use exercises A/B ([exercises.md](exercises.md)) for the choice and predictions. After the run, update `MENTAL_MODEL.md` with
the observation, which belief changed and why, and the next useful action. Useful learning can
come without a score improvement; model-building must still advance the user's research goal.
For the source reasoning, read [Bayesian experimental design](research_taste.md#bayesian-experimental-design).
<!-- PI/OpenAI: from wassname's research-stage and GPU-budget guidance, with sources in the linked reference. -->

## Turn evidence into a research decision

The purpose is to advance the user's research goal. Completing a report is supporting work.
In the reply, show the decisive observations with their controls and denominators, explain
what they change about the diagnosis, and identify the next experiment or repair and its
expected distinguishing result. Separate observations from suspected causes. State what
you actually executed or queued; a recommendation is not an action. Link the run log and raw
records for inspection, but a path alone does not satisfy "show the results".

Report progress against research questions, not just completed runs. A buggy or insufficiently
investigated run leaves the question inconclusive. Work through the data, logs, and code over
successive debugging iterations: fix bugs, improve misleading metrics, inspect actual examples,
and rerun. Show what each iteration changed in the explanation and what remains unchecked.
A negative conclusion needs a stated scope and evidence against plausible alternatives; a count
of debugging rounds alone is not enough. For a brief update, use `busy`'s research-question states.
<!-- PI/OpenAI: align research conclusions with wassname's question-led busy framing. -->

Missing evidence blocks the next experiment only when it could invalidate that experiment,
make it uninterpretable, or create an unacceptable cost or risk. Explain that connection.
Otherwise investigate it alongside useful authorized work. Reporting defects are not
automatic training checks. Keep the full checks below; use them to choose what to do next.
<!-- Codex: addresses audits that listed checks but hid decisive evidence and delayed experiments. -->

## How ML debugging differs

> broken RL code almost always fails silently, where the code appears to run fine except that the agent never learns how to solve the task. -- Achiam

> If one part is broken, the other parts can adapt and still achieve roughly acceptable performance -- Goodfellow, Bengio and Courville

> The challenge lies in the fact that you can make these mistakes, train a model without it ever crashing, and still get a decent performance... -- Sanh

Write inline diagnostic expectations in `run.md`, beside the metrics and examples they interpret.
State expectations before the run; quote important expected-versus-observed divergences afterward
and say which belief they change. [diagnostic_statements.md](../../../ml-debug-logging/references/diagnostic_statements.md) distinguishes
supported `SHOULD:` predictions from `TODO validate:` hypotheses.
<!-- PI/OpenAI: route inline predictions to their canonical definition; CLAUDE 2026-11-15: that definition now lives in this repository. -->

### Expensive runs

> Although one might think we would spend most of our time trying to maximize performance on the validation set, in practice we spend the majority of our time trying to gain insight into the problem -- Godbole, Dahl, Gilmer, Shallue and Nado

If it takes 5 hours to run, we might only get 4 runs a day, so we need to make them as
informative as possible. We can't schedule a sweep or ablation of 100+ runs, so we make multiple
changes that will have separate and distinguishable effects on the metrics. What you learn is the
effect of each change given the others, so record it that way in the mental model. - wassname
<!-- CLAUDE: last sentence is mine (Sculley's CACE, in README). -->

### How agents fail

> Trying an experiment and seeing it fail gives little information by itself. When an experiment fails, it is tempting to conclude "I tried X and it didn't work". However, if X is a high-level conceptual approach, then a more correct conclusion is "I tried an implementation comprising 0.1% of the possible implementations of X, and observed that that particular implementation did not work". -- Steinhardt

> Insufficient skepticism doesn't *feel* like insufficient skepticism from the inside. It just feels like doing research. -- Nanda

Nanda's "fail fast" advice is for a human who over-commits to a direction for a year. Agents fail
the other way: they skim the log until a line looks like a reason to stop, find a reading of the
task that permits stopping, or change one hyperparameter and call the idea dead. The other habits
this file is written against: slipping into compliance-auditor mode (recomputing summary tables to
exact agreement, filing routine per-job memos, or delegating "blind" subagent reviews while never
reading your own script against your mental model or following clues); settling on the first
hypothesis because it arrived first; treating learning rate and batch size as the whole option
space; writing a probe script beside the training script, which then has its own bugs; reading the
last twenty lines of the log; and writing a diagnosis in the tone of a fact when a competing
explanation fits the same evidence.
<!-- CLAUDE: wassname's observations from autoresearch runs ("give up too easy", "skim until they
find a reason", side-cars, hyperparameter obsession); my wording. -->

## What to keep in the repo

Defaults for a long research loop (runs of an hour or more, a novel method, an agent working
overnight). A short debugging call on an existing script creates none of these.

Do not write a separate probe script. Build up the one training script so it has all the metrics
you need inline as you go, with short interpretable demos at many stages: init, mid train, post
train, eval, then one long unclipped demo at the end. Demos and probes should not be separate
runs, they should be quick sanity checks inside the main train script, and the script should write
`run.md` in Markdown so the log diagnoses in situ instead of needing a second pass. That is how a
lot of nights get wasted and agents go off track: they make side-cars with their own separate bugs
and weird correlational measurements, and have nothing to show for it. If we work on the training
script we watch it get better, we reuse the same code, we understand it better, and we squash the
bugs. - wassname

`train.py`, run directories, `run.md`, `SHOULD`/`TODO validate` statements, comparative result
tables, raw JSONL/Inspect records, and the foreground smoke test (`BEARTYPE=1`) are defined in
[ml-debug-setup](../../../ml-debug-setup/SKILL.md) and
[ml-debug-logging](../../../ml-debug-logging/SKILL.md). Keep demos inside the training script and
read them before the metrics as the first sanity check (wassname 2026-10-04: "the most important
part").

The timing pilot and the job label: [running.md](running.md).

`MENTAL_MODEL.md`, under one page, with two sections:

- **Current model:** the best explanation so far, uncertainties, and predictions. A wrong model
  is better than an unfalsifiable one; record unknowns without forcing a finished theory.
- **Dated clues:** short observations not yet accounted for by the current model. Use shared
  jargon, enough context to identify the stage or condition, and a source log or journal link.
  Keep observations separate from suspected causes.

As clues accumulate, revise and **simplify** the current model to account for them, cite the dated
evidence, and state which belief changed and why. When a cleaner mechanism explains several clues,
collapse the model and drop superseded hacks or premises instead of bolting on caveats. Remove an
absorbed clue from the pending section only when its original observation remains in the linked log
or journal. Preserve unresolved contradictions; do not rewrite observations to fit the explanation.
<!-- PI/OpenAI: wassname's dated clues proposal; keep the model short and the evidence recoverable. -->

- Retrodict: for the last several results, would the model have predicted them? For each miss,
  which belief caused it? Revise that belief and cite the log or journal line.
- Ceiling: for each part of the method, what is the best it could do (the target it imitates, a
  reference, an oracle)? Has that been measured on the current evaluation? If not, say so.
- Predict before each run (ex B). The model's quality is its record of predictions, not its length.

Read it at the start of every turn. The filled form for each run is appended to whatever run log
the repo already keeps. For the source of these steps, see
[research_taste.md](research_taste.md#predictive-models-jiao).
<!-- CLAUDE: LUCID3 backtests (2026-10-14, local slop/research/20261014_mental_model_backtest.md):
18 runs, 3 versions of this instruction. Forecast accuracy did not differ; this text is kept only
because it is shorter. Untested: giving the agent the project's own prediction record. -->

## Language

For explaining findings from the reader's existing knowledge, use `annoy-less`.
<!-- PI/OpenAI -->

LLMs of 2026 are trained to compress speech and use folky or humanistic language, but it's better
for the agent (and user) to move toward field standard language, it's precise instead of ambiguous
and communicates more bits of information. They should build a short list of jargon used in the
main reference paper. Also try to use the user's own language to reduce the translation burden on
them, but if they are vague use the proper term as well with theirs in parentheses. It's also good
to include redundant context, for example "the knob" is imprecise and lacks context, "the grad
norm" is precise but lacks redundant context, "the grad norm in #1" refers to some doc the user
can't see, while "the grad norm of the kl loss in the 2nd part of training" is precise while
reminding the user of lots of relevant context in their own language. - wassname

Keep the list in `docs/JARGON.md` when working in a long loop.

Take the names from the latest one or two papers the work builds on, and from their code, before
any name of your own. A name you must coin is unique in the project, says what the thing is, and
is long enough to signpost: "token-edit pair", not "twin"; "latent classes", not "classes";
"the state-dependent part of the slope", not "the gates" on first use. A coined short term requires every
later reader to look up its definition. Agents do not open `JARGON.md` before they coin a term, so
enforce the banned terms with a lint on the files that agents write.
<!-- CLAUDE (PI, Fable), 2026-11-15: wassname had to correct "code", "slot" and "twin" in one
session although the project's JARGON.md existed; a regex hook on written files did catch a
banned word the same day. -->
