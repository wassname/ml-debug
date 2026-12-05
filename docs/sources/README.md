# Source archive

Original material behind the [folklore quotes](../../README.md#folklore) and [debugging skill](../../skills/ml-debug/SKILL.md). The skill's [references](../../skills/ml-debug/references/) are guidance, not source copies.

- [Full sources](full/): the complete text of the named work, chapter, talk, or edition. Use the original to check equations, tables, figures, and words garbled by automatic captions.
- [Excerpts and notes](excerpts/): selected source text, with notes clearly distinguished from quotations.

Keep the original URL and version with each copy. Confirm that the copy covers the named work before filing it under `full/`.

Store the complete chapter, article or report that a claim depends on, and no more. Never store a summary here: a summary cannot be checked against the original, and a later reader will mistake it for the source. Guidance and summaries belong in the [skill references](../../skills/ml-debug/references/).

A book is stored by chapter, chosen by which chapters a quote or claim depends on. A chapter can be compared with the original; a whole book costs far more for the same evidence. Books that no claim depends on are linked below and not copied.
<!-- Drafted by PI/OpenAI. -->

## Start here

- Training a neural network: [Karpathy, *A Recipe for Training Neural Networks*](full/training/karpathy_recipe_training_nn_2019.md). Inspect data, establish a baseline, overfit a small batch, then add complexity.
- Debugging RL: [Andy Jones, *Debugging RL, Without the Agonizing Pain*](full/reinforcement-learning/andyljones_rl_debugging.md). Isolate failures with small environments and agents; investigate anomalies before tuning.
- Choosing experiments: [Google's *Deep Learning Tuning Playbook*](full/training/google_tuning_playbook.md). Separate useful questions from tuning details and make expensive runs informative.
- Developing research judgment: [Neel Nanda, *How to Become a Mechanistic Interpretability Researcher*](full/research-practice/nanda/nanda_how_to_mech_interp.md) and [research-process guide](full/research-practice/nanda/nanda_research_process_explore_understand_distill.md). Skepticism, exploration, understanding, and communicating evidence.

## General debugging and training

For a procedure, use the [debugging playbook](../../skills/ml-debug/references/playbook.md), [diagnostics](../../skills/ml-debug/references/debugging/diagnostics.md), or the [checklist](../../skills/ml-debug/references/debugging/checklist.md).

- [Agans, *Debugging*](full/agans/): the [contents](full/agans/00_contents.md), [ch. 1 Introduction](full/agans/01_introduction.md) and [ch. 2, the nine rules](full/agans/02_the_rules.md). Agans publishes ch. 1 and ch. 2 free on [his own site](https://www.debuggingrules.com/). The war stories are not copied: he walks all nine rules through one story in [*A Debugging Primer*](full/debugging/agans_debugging_primer_2003.md), chapter 12 of the book, printed in *Computerworld* with the publisher's permission. The [Remember summaries](excerpts/agans_remember_summaries.md) from ch. 5, 7 and 11 are kept as an excerpt, because the folklore quotes them.
- [Goodfellow, Bengio and Courville, ch. 11](full/course-material/goodfellow_ch11_practical_methodology.md): practical methodology; interacting components can compensate for bugs. [Ch. 15](full/course-material/goodfellow_ch15_representation_learning.md) covers representation learning.
- [Stanford CS231n](full/course-material/cs231n_neural_networks_3.md), [CS229 advice](full/course-material/cs229_ml_advice.md), and [Full Stack Deep Learning lecture 7](full/course-material/fsdl_spring2021_lecture7.md): training checks and troubleshooting.
- [Victor Sanh](full/training/sanh_simple_considerations_hf_2021.md), [Karpathy's common mistakes](full/discussions/karpathy_common_mistakes_tweet_2018.md), and [Karpathy's diagnostics notebook](full/training/karpathy_nn_zero_to_hero_lec4_diagnostics.md): silent implementation errors and inspecting training internals. See the separate [reading notes](../../skills/ml-debug/references/debugging/source_notes.md).
- [Slav Ivanov's 37 reasons](full/training/slavv_37_reasons_nn.md) and its [Reddit discussion](full/training/reddit_37_reasons_nn_6pfsyk.md): candidate causes to investigate, not a diagnosis by checklist.
- [McCandlish et al., large-batch training](full/papers/mccandlish_2018_large_batch.md): batch-size scaling and gradient noise.

## Data, labels, leakage, and evaluation

For LLM-based evaluation, start with [judge guidance](../../skills/ml-debug/references/judges/llm_judges.md); for controlled comparisons, use [sweeps](../../skills/ml-debug/references/research/sweeps.md).

- [Andrew Ng, *Machine Learning Yearning*](full/ng_ml_yearning_error_analysis.md): categorize real errors before deciding what to improve.
- [Vincent Warmerdam, *Bad Labels*](full/debugging/koaning_bad_labels.md): inspect label errors, including validation labels.
- [Michael Lones, *How to avoid machine learning pitfalls*](full/papers/lones_2021_ml_pitfalls.md) and [Pedro Domingos, *A Few Useful Things to Know about Machine Learning*](full/papers/domingos_2012_few_useful_things.md): experimental design, overfitting, contamination, and common methodological errors.
- [Evan Miller, *Adding Error Bars to Evals*](full/papers/miller_2024_error_bars_evals.md): [resampling](full/papers/miller_2024_error_bars_evals.md#31-resampling), [sampling temperature](full/papers/miller_2024_error_bars_evals.md#33-dont-touch-the-thermostat), [paired comparisons](full/papers/miller_2024_error_bars_evals.md#42-paired-analysis), and [power analysis](full/papers/miller_2024_error_bars_evals.md#5-power-analysis).
- [LLM judge biases](excerpts/llm_judge_biases.md): mixed paper excerpts and practitioner notes on position, verbosity, self-preference, and related biases. Read its provenance warning; it is not one primary source. More recent source discussion is in the [judge literature review](../../skills/ml-debug/references/judges/llm_judge_litreview.md).
- [Gwern, *The Neural Net Tank Legend*](full/debugging/gwern_tank.md): a warning about appealing shortcut-learning stories whose historical evidence is weak.

## Reinforcement learning

Use [ml-debug-rl](../../skills/ml-debug-rl/SKILL.md) for probe environments, policy/value diagnostics, and reference-implementation checks.

- [Andy Jones](full/reinforcement-learning/andyljones_rl_debugging.md) and [Joshua Achiam, *Spinning Up as a Deep RL Researcher*](full/debugging/spinningup_researcher.md): why apparently running RL code can still be broken; how to localize faults.
- [Matthew Rahtz, *Lessons Learned Reproducing a Deep RL Paper*](full/reinforcement-learning/amid_fish_reproducing_deep_rl.md): implementation bugs, reference comparisons, and thinking carefully between costly runs.
- John Schulman, *Nuts and Bolts of Deep RL Research*: [2017 Bootcamp full talk transcript](full/talks/schulman_nuts_bolts_deeprl_bootcamp_2017_subtitles.md), [December 2016 slides](full/reinforcement-learning/joschu_nuts_and_bolts.md), and [Falcon's notes](full/project-readmes/williamfalcon_deeprl_hacks.md).
- [Henderson et al., *Deep Reinforcement Learning that Matters*](full/reinforcement-learning/henderson_2018_deep_rl_matters.md) and [Alex Irpan, *Deep Reinforcement Learning Doesn't Work Yet*](full/reinforcement-learning/alexirpan_rl_hard.md): seeds, implementation sensitivity, and limits on interpreting failed runs.
- [Huang et al., *The 37 Implementation Details of PPO*](full/training/cleanrl_37_ppo_details.md): implementation details linked to reference code.
- Practitioner discussions: [debugging tips](full/discussions/reddit_rl_debugging_tips_9sh77q.md), [practical tips](full/discussions/reddit_rl_practical_tips_7s8px9.md), and [roadblocks](full/discussions/reddit_rl_roadblocks_bzg3l2.md). These are community reports, not controlled studies. Other Reddit files collect talk/resource discussions.

## Transformers, fine-tuning, and steering

Start with [transformer/LLM guidance](../../skills/ml-debug/references/debugging/transformers.md), including its activation-steering section. The cache is stronger on training failures than on steering: some steering papers are linked from that reference but are not stored here.

- [Hugging Face, debugging the training pipeline](full/training/documentation/hf_llm_course_ch8_4_debugging_pipeline.md): walk through data, tokenization, batches, and the training loop.
- [Unsloth troubleshooting](full/training/documentation/unsloth_troubleshooting_faqs.md), [Axolotl debugging](full/training/documentation/axolotl_debugging.md), and [Axolotl stability](full/training/documentation/axolotl_training_stability.md): chat templates, label masks, caches, learning rate, and training diagnostics. Version-dependent practitioner documentation.
- [Karpathy's nanochat experiment log](full/training/karpathy_nanochat_experiments.md): actual changes, comparisons, and failures while developing a transformer. A development log, not a controlled benchmark of every choice.
- [Bekman's underflow/overflow debugger](full/training/documentation/bekman_debug_utils_transformers.md) and [ML Engineering instability notes](full/debugging/bekman_ml_engineering_instabilities.md): numerical failures and the steps preceding a loss spike.
- [Phil Wang's x-transformers README](full/project-readmes/lucidrains_x_transformers_readme.md): implementation recipes, normalization, and stability techniques. [His issue replies](excerpts/lucidrains_issue_replies.md) are the only place he says whether a surprising line is a bug, a constraint, or a scale artefact.

## Disclosed model-training recipes

Use model-team reports to recover training recipes and compare implementations; their benchmark scores do not validate a recipe for a different model or budget.

- [OLMo 3](full/reports/olmo3_technical_report.md): model stages, data, evaluation, and the released training flow. [OLMo-core README](full/project-readmes/olmo_core_readme.md) describes its implementation project.
- [MAI-Thinking-1](full/reports/mai_thinking_1_technical_report.md): reasoning-model development, RL, infrastructure, and system-level trade-offs.
- [Hermes 4](full/reports/hermes4_technical_report.md): data curation, reasoning control, and evaluation. [Atropos README](full/project-readmes/nous_atropos_readme.md) describes the LLM RL framework.
- [DeepSeek-V3](full/reports/deepseek_v3_technical_report.md): architecture, numerical precision, infrastructure, and the training schedule.
- [Qwen3](full/reports/qwen3_technical_report.md): pretraining/post-training, thinking modes, data filtering, and on-policy distillation.
- [Llama 3](full/reports/llama3_herd_technical_report.md) and [OPT-175B](full/reports/opt175b_technical_report.md): large-run engineering, interruptions, and instability/recovery experience.

The [project READMEs](full/project-readmes/) describe implementations; they do not contain the code.

## Physics-informed neural networks

The [PINN papers](full/papers/pinn/) are PDF text conversions checked against the original pages. Steve Brunton's [full introductory talk transcript](full/talks/pinn_intro_transcript.md) is separate from the [talk notes and selected quotes](excerpts/pinn_talk_notes.md). Use [ml-debug-pinn](../../skills/ml-debug-pinn/SKILL.md) for the debugging procedure.

## Research practice and engineering judgment

Use [research_taste.md](../../skills/ml-debug/references/research/research_taste.md) for the source-led guide.

- Nanda: [explore, understand, distill](full/research-practice/nanda/nanda_research_process_explore_understand_distill.md), [key mindsets](full/research-practice/nanda/nanda_research_process_key_mindsets.md), [research taste](full/research-practice/nanda/nanda_research_process_research_taste.md), and [paper writing](full/research-practice/nanda/nanda_highly_opinionated_ml_paper_writing.md). The [shared draft](full/research-practice/nanda/nanda_research_process_shared_draft.md) contains expanded material; distinguish it from the published posts.
- [Chris Olah, *Research Taste Exercises*](full/research-practice/olah_research_taste_exercises.md) and [Jacob Steinhardt, *Research as a Stochastic Decision Process*](full/research-practice/steinhardt_research_stochastic_decision_process.md): developing judgment and choosing research actions.
- [Patrick Kidger, *Just Know Stuff*](full/debugging/kidger_just_know_stuff.md), [Ulisse Mini on programming](full/research-practice/ulisse_how_to_get_good_at_programming.md), and [John Wentworth on gears-level models](full/research-practice/wentworth_gears_level_models.md): understanding systems rather than accumulating fixes.
- [Sculley et al., *Hidden Technical Debt in Machine Learning Systems*](full/papers/sculley_2015_hidden_technical_debt.md): entanglement, hidden dependencies, and maintenance costs.
- [Gwern, *Unseeing*](full/debugging/gwern_unseeing.md): why familiarity makes mistakes hard to notice. [Catherine Olsson and 80,000 Hours](full/research-practice/olsson_80000hours_ml_engineering_ai_safety.md) covers research-engineering skills for AI safety.

## Time-series forecasting

Use [time-series guidance](../../skills/ml-debug/references/debugging/time_series.md) for temporal evaluation and leakage checks.

[fpp3/](full/fpp3/) contains chapter-level copies of Hyndman and Athanasopoulos's *Forecasting: Principles and Practice*, third edition, plus its preface, appendices, and back matter. Useful entry points:

- [Graphics](full/fpp3/02-time-series-graphics.md), [decomposition](full/fpp3/03-time-series-decomposition.md), and [features](full/fpp3/04-time-series-features.md): inspect the series before modeling.
- [The forecaster's toolbox](full/fpp3/05-forecasters-toolbox.md): baselines, accuracy measures, and rolling-origin evaluation.
- [Regression](full/fpp3/07-time-series-regression.md), [exponential smoothing](full/fpp3/08-exponential-smoothing.md), [ARIMA](full/fpp3/09-arima-models.md), and [dynamic regression](full/fpp3/10-dynamic-regression.md): reference methods.
- [Practical issues](full/fpp3/13-practical-issues.md): missing data and other complications; distinguish retrospective repair from information available at forecast time.

## Books not copied

These are linked, not stored, because no quote or claim here depends on them. The local Markdown conversions, with their own conversion scripts, are outside this repository.

- Sutton and Barto, *Reinforcement Learning: An Introduction*, 2nd ed. (2020): [incompleteideas.net/book/the-book.html](http://incompleteideas.net/book/the-book.html)
- Bishop, *Pattern Recognition and Machine Learning* (2006): [microsoft.com/en-us/research/publication/pattern-recognition-machine-learning](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)
- Murphy, *Probabilistic Machine Learning* (2022): [probml.github.io/pml-book](https://probml.github.io/pml-book/)
- Axler, *Linear Algebra Done Right*, 4th ed. (2024): [linear.axler.net](https://linear.axler.net/)
- Nocedal and Wright, *Numerical Optimization*, 2nd ed. (2006): [link.springer.com/book/10.1007/978-0-387-40065-5](https://link.springer.com/book/10.1007/978-0-387-40065-5)

The Goodfellow, Bengio and Courville book is the exception: its [ch. 11](full/course-material/goodfellow_ch11_practical_methodology.md) and [ch. 15](full/course-material/goodfellow_ch15_representation_learning.md) carry claims in the [playbook](../../skills/ml-debug/references/playbook.md), so those two chapters are stored. The full book is at [deeplearningbook.org](https://www.deeplearningbook.org/).
