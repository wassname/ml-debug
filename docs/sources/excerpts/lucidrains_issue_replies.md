# lucidrains, on reference code, papers, and his own priors

Phil Wang (lucidrains) writes no essays, gives no talks, and his site is a bio. What he does write is issue replies in his own repositories, where he says which part of a report is a bug, which is intended, and how he decides. These eight are quoted from 1,480 of his comments across 93 repositories (2020-2026); they are chosen because each states a judgement that transfers beyond the repository it was written in. The comments were collected by searching issues with `commenter:lucidrains` over ten phrasings (intended, not a bug, by design, on purpose, is intentional, as intended, deliberate, not a mistake, you are right, good catch), then fetching every comment on the 267 matching issues and keeping the ones he wrote. This is not a body of advice: about 1 in 70 of his comments says anything of the kind, so treat it as a handful of primary-source statements, not a guide.

## The paper can be wrong, and the reference implementation is the tie-breaker

On a diffusion schedule that disagreed with the AlphaFold 3 paper, 3 August 2024 ([comment](https://github.com/lucidrains/alphafold3-pytorch/issues/124#issuecomment-2267069132)):

> the paper is lacking on an explanation on these tiny differences. **i have also come across an error in their pseudocode for their diffusion transformer, which is why i do not totally trust the paper yet** until a few more revision, and relying on Karras' original formulations

Two days later, after the reporter re-read the paper and concluded the code was right ([comment](https://github.com/lucidrains/alphafold3-pytorch/issues/124#issuecomment-2269042238)):

> thanks Fandi, **let's go with your intuition that there may be a bug in the paper (would not be the first)**. i will continue to keep the formulation from Tero Karras just in case

And on a disagreement with OpenFold's binning code, where he could not see the reason, 4 September 2024 ([comment](https://github.com/lucidrains/alphafold3-pytorch/issues/201#issuecomment-2330280511)):

> let's just do it their way, **there must be a good reason for the squaring**

## A negative result at small scale may be a scale result

Same thread, 3 August 2024 ([comment](https://github.com/lucidrains/alphafold3-pytorch/issues/124#issuecomment-2267074813)):

> hmm, i highly doubt it is stable. take it from someone who knows transformers well
>
> yes, they are missing the residual.
>
> **you are probably doing things too small scale to notice**

## What looks wrong may be intended, and the constraint decides whether it applies to you

Two reports in one thread, 13 July 2022 ([comment](https://github.com/lucidrains/imagen-pytorch/issues/110#issuecomment-1182656480)):

> so the second was indeed a :bug: , fixed in the latest patch
>
> the first is intended behavior unfortunately; **for distributed training to work, this was a sacrifice i had to make**, but i intend to bring it back so you can still do it the way you have it, when training on a single GPU

## His own priors, marked as his own

On sharing GAN samples between generator and discriminator, 13 November 2023 ([comment](https://github.com/lucidrains/magvit2-pytorch/issues/8#issuecomment-1808664546)):

> yea, so actually it is intentional, as **when i used to build GANs, i've tried it this way but didn't see better results**
>
> **do you know if in the paper they did it the way you describe? and are there papers that show this makes a difference?**

On whether a newer attention variant is worth adopting, 22 August 2023 ([comment](https://github.com/lucidrains/isab-pytorch/issues/1#issuecomment-1688651159)):

> i actually think self-attention will be hard to beat, even if it does not account for permutation invariance
>
> **a lot of the exotic types of attention don't work out. in fact, i've tried ISAB architecture for a contracting project and it underperformed regular self-attention.** however, if you are trying to innovate for longer context, i think that is worth exploring

On how much support a technique has, same thread ([comment](https://github.com/lucidrains/isab-pytorch/issues/1#issuecomment-1688778348)):

> **I can count on one hand the number of papers that use this**, so you are breaking new grounds

## How this bears on debugging

The transferable part is the decision order, stated three ways above: when your code disagrees with the paper, first check whether the paper or its pseudocode is wrong, then whether the deviation is a constraint that does not apply to you, then whether the result is a scale artefact. He names which of the three he is in, and asks for evidence when he does not know.

His repository READMEs carry the same habit in miniature, with "Update:" lines that say what he has since tested and what he still has not. See [x-transformers](../full/project-readmes/lucidrains_x_transformers_readme.md).
