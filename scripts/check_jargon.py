#!/usr/bin/env python3
"""Enforce banned terms from docs/JARGON.md on skill prose.

Usage:
  python3 scripts/check_jargon.py [FILE ...]
  python3 scripts/check_jargon.py --all

With no paths, checks skills/*/SKILL.md. With --all, checks skills/**/*.md.
Skips fenced code blocks, blockquotes (>), inline code, HTML comments, and URLs.
Exits 1 if any banned term is found.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JARGON_PATH = ROOT / "docs" / "JARGON.md"

INLINE_CODE = re.compile(r"`[^`\n]+`")
QUOTED = re.compile(r'"[^"\n]{1,160}"')
URL = re.compile(r"https?://\S+")
FOOTNOTE_REF = re.compile(r"\[\^[^\]]+\]")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
MD_LINK_TARGET = re.compile(r"\]\(([^)]+)\)")

# Exact literal domain phrases listed under "Allowed literal contexts" in docs/JARGON.md.
ALLOWED_CONTEXTS = [
    re.compile(r"\brobot\s+arm\b", re.IGNORECASE),
    re.compile(r"\b(?:per-layer|nonlinear|scalar|zero-|one_sided|all)\s*gates?\b", re.IGNORECASE),
    re.compile(r"\bgate\s+derivative\b", re.IGNORECASE),
    re.compile(r"\ba\s+profile,\s+a\s+gate\b", re.IGNORECASE),
    re.compile(r"\bevery\s+gate\s+zero\b", re.IGNORECASE),
    re.compile(r"\bHaize\s+Labs,\s+verdict\s+docs\b", re.IGNORECASE),
    re.compile(r"\bMoonshot(?:/Kimi\b|\s+\(Kimi\)|\s+AI\b)"),
    re.compile(r"\bclean\s+(?:bases?|base\s+pretraining|labels|slide\s+transcript)\b", re.IGNORECASE),
]


def load_rules(jargon_path: Path) -> list[tuple[str, str, bool]]:
    """Parse (banned_term, preferred_term, case_sensitive) from checked tables in docs/JARGON.md."""
    rules: list[tuple[str, str, bool]] = []
    in_checked_section = False
    case_sensitive = False
    for line in jargon_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            in_checked_section = (
                "Toolkit-specific names" in stripped or "Grader-folk" in stripped
            )
            case_sensitive = "Toolkit-specific names" in stripped
            continue
        if not in_checked_section:
            continue
        if (
            not stripped.startswith("|")
            or stripped.startswith("|---")
            or stripped.startswith("| say ")
            or stripped.startswith("| write instead ")
        ):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) < 2:
            continue
        say, not_col = cells[0], cells[1]
        for term in re.findall(r"`([^`]+)`", not_col):
            # Case-sensitive rules for ALL-CAPS / anchor tokens; case-insensitive for prose phrases.
            term_cs = case_sensitive and (term.isupper() or term.startswith("#"))
            rules.append((term, say, term_cs))
    if not rules:
        raise RuntimeError(f"No banned-term rules parsed from {jargon_path}")
    return rules


def compile_rule(term: str, case_sensitive: bool) -> re.Pattern[str]:
    flags = 0 if case_sensitive else re.IGNORECASE
    escaped = re.escape(term)
    if term.startswith("#"):
        return re.compile(escaped + r"(?![A-Za-z0-9_-])", flags)
    return re.compile(r"(?<![A-Za-z0-9_-])" + escaped + r"(?![A-Za-z0-9_-])", flags)


def iter_prose_lines(text: str):
    """Yield (lineno, masked_prose, raw_line) skipping code fences, blockquotes, and comments."""
    text = HTML_COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    in_code = False
    for lineno, raw in enumerate(text.splitlines(), 1):
        if raw.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or raw.lstrip().startswith(">"):
            continue
        # Mask inline code, URLs, footnote labels, and quoted examples (except frontmatter description).
        masked = INLINE_CODE.sub("`code`", raw)
        masked = URL.sub("https://url", masked)
        masked = FOOTNOTE_REF.sub("", masked)
        if not raw.lstrip().startswith("description:"):
            masked = QUOTED.sub('""', masked)
        for pat in ALLOWED_CONTEXTS:
            masked = pat.sub(lambda m: " " * len(m.group(0)), masked)
        yield lineno, masked, raw


def check_file(path: Path, compiled: list[tuple[re.Pattern[str], str, str]]) -> list[tuple[int, str, str, str]]:
    text = path.read_text(encoding="utf-8")
    hits: list[tuple[int, str, str, str]] = []
    for lineno, masked, raw in iter_prose_lines(text):
        for pat, term, say in compiled:
            if term.startswith("#"):
                # Anchors live inside markdown link targets like ](../ml-debug/SKILL.md#the-steps).
                for target in MD_LINK_TARGET.findall(raw):
                    if pat.search(target):
                        hits.append((lineno, term, say, raw.strip()))
            elif pat.search(masked):
                hits.append((lineno, term, say, raw.strip()))
    return hits


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--all" in args:
        paths = sorted((ROOT / "skills").rglob("*.md"))
    elif args:
        paths = [Path(a) for a in args]
    else:
        paths = sorted((ROOT / "skills").glob("*/SKILL.md"))

    rules = load_rules(JARGON_PATH)
    compiled = [(compile_rule(term, cs), term, say) for term, say, cs in rules]

    total = 0
    for path in paths:
        rel = path.resolve().relative_to(ROOT) if path.resolve().is_relative_to(ROOT) else path
        for lineno, term, say, snippet in check_file(path, compiled):
            total += 1
            print(f"{rel}:{lineno}\t{term} -> {say}\t| {snippet[:100]}")

    print(f"\nChecked {len(paths)} files against {len(rules)} rules from docs/JARGON.md: {total} hits.")
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
