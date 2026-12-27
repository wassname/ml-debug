# Local Instructions

## Quote-first evidence

When adding evidence or appendix material for this skill, prefer the expert's
own words over assistant synthesis. These sources are high-level SME material,
often above current frontier LLM taste and more diverse than model priors.
Quoting them is grounding data; rewording them injects assistant bias.

- Use generous quote blocks, usually 2-3 sentences or a full paragraph.
- Preserve the author's paragraph flow. Do not insert blank blockquote lines
  between sentences from the same paragraph; it makes expert prose harder to
  read and adds fake structure.
- Keep editorial text sparse and mostly for routing: why this source is here,
  when to read it, and what local file it supports.
- Do not atomize useful source material into tiny one-line quotes when a longer
  block preserves the author's reasoning.
- Put lower-relevance sources in "See also" rather than forcing a synthetic
  narrative around them.
- In `SKILL.md`, link to focused references instead of copying a long assistant-written summary.

## Forms

> I've tried script and hooks. more reliable is a form to fill and show user in authoritative terms and emphasis -- wassname

## Where files go

<!-- PI/OpenAI -->
- `skills/<installed-name>/SKILL.md` is the entry point for each skill.
- Put scripts an agent runs and references or examples it reads under the skill that uses them. Put copyable templates in that skill’s `assets/`.
- `docs/sources/` separates full texts, excerpts, and unchecked copies; `examples/` holds standalone demos; root `scripts/` is for repository-wide maintenance.

## Names

Prefer standard terms from each field's canonical references (Goodfellow ch. 11, Agans, Ng, Miller, Cover & Thomas, Nocedal & Wright, Sutton & Barto, PyTorch/Hugging Face docs, Transformer Circuits, DAPO/GKD, and LessWrong epistemics) over coined project words or informal LLM metaphors. Full field glossary, toolkit names, and allowed domain exceptions: [docs/JARGON.md](docs/JARGON.md). Run `just jargon` after editing any `SKILL.md` (and `just jargon-all` to check references too). Rows below mix canonical terms with actions rather than literal find-and-replace.

| write instead | not | context |
|---|---|---|
| condition, treatment, control (experimental design) | `arm`, `leg` | experimental variants |
| parameter or threshold (name the exact one) | `knob`, `dial` | configurable settings |
| check, filter, or milestone condition | `gate` (except NN gates) | workflow checks |
| conclusion, decision, or judgment | `verdict` | post-evidence judgment |
| release, merge, or promote | `ship` | advancing verified work |
| state what passed or was absent (e.g. verified, defect-free) | `clean`, `cleanly` | avoid vague quality labels |
| Direct observations / Full table and controls / Competing causes | `LOOK`, `NULL`, `CAUSES`, `Complete table audit`, `blind evidence ledger` | `ml-debug` Phase 1 and Phase 2 names |
| inspect, debug, read raw data and code | `audit` (except Petri alignment audits / legacy `ml-debug-audit` slug) | post-run debugging (avoid compliance-clerk mode) |
| read raw data and code yourself / unprimed second-family review | `blind-test`, `blind test`, `blind audit`, `blind eyes`, `forensic evidence lock` | avoid outsourcing debugging or passive checklist mode |
| precondition / fail-fast assertion | `fail-loud guard` | runtime invariant checks |
| separate probe script | `side-car probe` | standalone diagnostic script |
| exploratory run | `moon-shot` | fast end-to-end attempt |
