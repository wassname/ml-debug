# Model surgery: what moved, and did it help?

<!-- Drafted by Pi / GPT-6.3 Astra, 2026-12-28. -->

For a claimed graft, merge or compression, show **one comparison** before recommending a recipe: `source → recipient | what changed | what stayed fixed | task score + cost before → after | what the comparison cannot tell us`. If the card says “merged”, check whether it evaluated the adapter at load time or the actual exported weights — and check merge precision: merging small deltas ($\|\Delta W\| \ll \|W\|$) in `bf16` (7 mantissa bits, ~0.8% step) quantizes away part of the update direction (`cos 0.88–0.92` vs `fp16` on a 35B spectral graft; see `concepts-character-training` `graft-dose.md` and `merged-weight-regularization.md` for full grafting, co-adaptation, and `W + ΔW` regularization concepts).

## What people mean by “graft”

**1. Task vector / delta graft.** Train an earlier checkpoint, then add `λ × (trained − earlier)` to its post-trained relative. A LoRA is a low-rank way to store an update; merging it back into *its own* base is not evidence it transfers to another model.

> Our method grafting consists of two main components: a scaled parameter delta derived from training on a donor model (i.e., a checkpoint from earlier in training), and an optional projection mask to protect sensitive weight directions when the new task data is far from the post-trained distribution. We display the core recipe in Algorithm 1.

[Wu, Zhang & Raghunathan, *Off-Policy Merging Beats On-Policy Self-Distillation*, 2026, Algorithm 1](https://arxiv.org/html/2610.05872v1). Test against **direct fine-tuning**, not just the unmodified recipient. In [a 300-chat Inkling Mini Base → Instruct run](https://github.com/wassname/character-constitutions/blob/3df4bb375a6a0fcf7a4527e4c234af178aa70b77/docs/results/20261212_inkling2mini_m9_300_graft.md#L18-L41), the unprompted graft beat plain Instruct on the character score (+0.396) but the difference vs direct SFT was +0.028 (90% interval −0.029 to +0.083). Both plain and graft scored 56/60 GSM8K. This tests a shared lineage, not unrelated backbones.

**2. Tensor transplant / splice.** Replace selected parameters, keeping the recipient's other tensors. [Caveling](https://huggingface.co/caveman-so/caveling-2-mini) is an attention fine-tune of Inkling 2 Mini. [The GGUF build script](https://huggingface.co/jimbothigpen/Inkling-2-Mini-Caveling-GSQ-RCO-GGUF/blob/main/graft_gsq_rco.py#L225) checks shapes and replaces 168 attention tensors, not GLM weights. [The packager's IQ3_S test](https://huggingface.co/jimbothigpen/Inkling-2-Mini-Caveling-GSQ-RCO-GGUF#quality-benchmarks) reports MMLU-Pro 57 → 65 correct out of 100 at 2,048 tokens, **38 → 27 truncations**. The attention precision changed too. Compare against base attention at the same precision; rerun with a longer budget to separate finishing from solving.

**3. Cross-architecture merging / model stitching.** A merge maps weights into a target; stitching connects modules at an activation boundary, often with a learned projection. Equal shapes don't guarantee aligned features. A shared loop only means each model reuses *its own* layers. [GLM-5.4](https://huggingface.co/zai-org/GLM-5.4/blob/main/config.json) has residual width 6,144 and repeats 28 layers twice; [Inkling 2 Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini/blob/main/config.json) has width 2,304 and repeats 12 three times. A whole unmodified GLM block does not fit that interface.

> In this work, we propose a cross-architecture merging framework based on optimal transport (OT) that aligns activations to infer cross-neuron correspondences between heterogeneous models. The resulting transport matrices are then used to guide direct weight-space fusion, enabling effective high-resource to low-resource transfer using only a small set of inputs.

[Cui et al., *Transport and Merge*, 2026, Table 1 and §5.4](https://arxiv.org/html/2602.05495v2). Llama 8B → Malaysian Llama 1B, MalayMMLU STEM: **42.61% base → 45.19% fusion → 46.58% with adaptation**. They also report a Qwen2.5-7B source with adaptation. Check direction in the [task config](https://github.com/chenhangcuisg-code/Cross-Architecture-Merging-for-Large-Language-Models/blob/6a822ef33d386585c57fa4e7cdd79925454336a7/scripts/run_train_final.sh#L342-L350) and [save call](https://github.com/chenhangcuisg-code/Cross-Architecture-Merging-for-Large-Language-Models/blob/6a822ef33d386585c57fa4e7cdd79925454336a7/generate_hot_residual.py#L1519): A is the saved 1B model despite `MODELS.md` calling it the donor. Ask for the layer map, calibration inputs and results before repair training.

**4. Teacher outputs are data, not weights.** In [Inkling Blocks](https://huggingface.co/spaces/Sarnavo/inkling-blocks), GLM-5.4 wrote [23 of 1,503 training examples](https://huggingface.co/datasets/Sarnavo/inkling-blocks-data). Rank-16 attention LoRA increased valid outputs from 769 to 826 in 900 runs; the blind visual comparison tied 44–44 with 12 draws. Without a matched replacement for those 23 rows, the gain belongs to the whole recipe. [PhoneRef](https://huggingface.co/spaces/gshost1/phoneref-writeup) is different again: “We also used GLM-5.4 to reword the instructions. Our simulator gave us the answers.” Check who wrote the **targets** before calling it [distillation](llm_distillation.md).

## Merges, Frankenmerges and loops

[MergeKit](https://github.com/arcee-ai/mergekit) calls layer assembly “Frankenmerging”. A **soup** averages compatible checkpoints. **TIES** trims small task-vector entries and reconciles signs; **DARE** randomly drops and rescales entries. A **Frankenmerge** copies layer ranges in a chosen order. Repeating a block with tied weights saves storage relative to storing separate copies, not the computation of the extra passes.

> The results indicate that TIES-Merge and Frankenmerging led to decreased performance in both MGSM-JA and JP-LMEH, suggesting unsuccessful merging. Notably, Frankenmerging resulted in a MGSM-JA score of 0, which is consistent with its general tendency to often produce models that fail to generate meaningful outputs.

[Akiba et al., *Evolutionary Optimization of Model Merging Recipes*, Tables 1 and 3](https://arxiv.org/html/2403.13187v2). On Japanese math, the best contributing 7B scored 30.0%, untuned DARE-TIES 35.2%, searched weight merge 52.0%, untuned 9B Frankenmerge 0%, searched 10B layer path 36.4%, combined 10B 55.2%. The combined model **lost** on the broader Japanese average vs the weight merge (66.2 vs 70.5). These are different sizes and search budgets, not a universal ranking. Keep search examples separate from test examples and compare to the strongest parent on each task.

Counterexample: [waspflannel's Qwen3-1.7B loop conversion](https://huggingface.co/waspflannel/Qwen3-1.7B-Looped-K4L2) averaged layer pairs, added per-pass LoRAs and distilled on 150M web tokens. Parameters fell 26%; held-out web perplexity rose only 17.87 → 20.07, **but GSM8K fell 84/100 → 0/100**. Inspect generated answers and formatting, not only next-token loss.

## Expert pruning, ablation and low-bit weights

**MoE pruning.** Separately record experts stored, experts called per token (top-k), expert width and recovery tokens. Removing experts is not the same as reducing top-k or replacing the MoE with a dense layer.

> Inkling 2 Mini started training with a sparsity of 48, with 8 experts being chosen out of 384. At a single point during midtraining, we pruned two-thirds of the experts, leaving the 128 experts that were most used in each layer. This was done to cut the total parameter count of the model, allowing it to run faster and on local hardware.

> After pruning, the model trained on 1T tokens distilled from a larger internal Inkling model. This step recovered the performance the model had before pruning by training the remaining experts to take over the work of the ones that were deleted.

[Thinking Machines Lab, *Inkling 2 Mini*, 2026-11-20](https://thinkingmachines.ai/news/inkling-2-mini/). Recovery is the lab's claim, not evidence for deletion alone. [rlkit's Trinkling, 2026-12-23](https://rlkit.github.io/research-in-public/trinkling/) cut 128 → 64, top-8 → 4 and width 1,152 → 512. Scoring by contribution beat call count on 4,096 held-out tokens (KL 1.31 vs 1.41 nats). At 4 bits on one RTX 5090, 18.2 → 6.5 GiB bought 180 → 216 tokens/s for one request. Before recovery, only 556/1,319 GSM8K answers finished with thinking on; **466/1,319 correct**, not 83% overall. The [later restaurant model](https://huggingface.co/rlkit/trinkling-order) did not retest math.

**Ablation** means removing a component and measuring the difference. **Abliteration** usually means editing a refusal-related direction. A change in refusal wording is not an answer-quality measurement.

> Refusals are counted with Heretic's keyword list on the first 150 tokens (direct) or on the final answer after thinking (up to 1,536 tokens).

[yanauto, *Inkling-2-Mini-heretic*, Results](https://huggingface.co/yanauto/Inkling-2-Mini-heretic#results): 100 → 6 keyword refusals on 100 direct-answer test prompts; zero-shot MMLU 78.7% → 78.0% on 1,000 questions. Check helpfulness on benign prompts and actual harms separately, with the intended thinking mode. Neither keyword counts nor MMLU establishes either property.

**“2-bit”** may describe only the expert codes. Count scales, unquantized layers and side files. Compare the deployed builds at the same context length, batch and token cap.

> Each build is a single GGUF named after its quantization identifier: `Inkling-2-Mini-GSQ-RCO-<ID>.gguf`. The bpw is the average bit-width over the whole file, **26.07B parameters**.

[ISTA-DASLab, *Inkling 2 Mini GSQ-RCO*](https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF): mean of AIME25, GPQA-D and LiveCodeBench v6 **88.61** as released, **87.86** at 3.50 bits/weight (11.43 GB), **83.52** at 2.75 (8.98 GB). For closer to two bits, [Egiazarian et al., AQLM, Table 15](https://arxiv.org/html/2401.06118v4) report Llama 2 70B at 2.07 bits after fine-tuning: MMLU 68.8 → 65.3%, GSM8K 56.3 → 47.9%. Measure the task you need.

## How common? Count releases separately from successful experiments

Hugging Face public Models tag totals on 2026-12-28: [mergekit 38,140](https://huggingface.co/models?other=mergekit), [abliterated 17,665](https://huggingface.co/models?other=abliterated), [2-bit 3,829](https://huggingface.co/models?other=2-bit), [expert-pruning 880](https://huggingface.co/models?other=expert-pruning), [frankenmerge 133](https://huggingface.co/models?other=frankenmerge), [grafting 28](https://huggingface.co/models?other=grafting). These are overlapping, inconsistently tagged repos across tasks, including repacks. They measure publishing activity, not users or success rates.

For example, following both pages of [the `inkling-2-mini` model search](https://huggingface.co/api/models?search=inkling-2-mini&limit=1000) returned 1,834 IDs. Of 14 repo names containing `graft` (case-insensitive, excluding owner), 13 belonged to one uploader. The other, [LoopGRAFT](https://huggingface.co/Pundarikaksh/loopgraft-inkling-2-mini-adapters), meant gradient routing. The Caveling splice above was **not** in that count. Search cards and build scripts as well as names.
