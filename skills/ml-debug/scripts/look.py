#!/usr/bin/env python3
"""Print records you did not choose from each data file, and the outline and warnings of each log.

usage: python3 look.py PATH [PATH ...]   (files or directories)
"""
import json
import random
import re
import sys
from pathlib import Path

DATA = {".jsonl", ".ndjson", ".csv", ".tsv"}
LOG = {".md", ".log", ".txt", ".out", ".err"}
FLAG = re.compile(r"(?i:\b(nan|inf)\b)|WARN|ERROR|\w+(Error|Warning)\b|Traceback|SHOULD|TODO|FIXME")


def sample_json(f: Path, seed: int) -> None:
    obj = json.loads(f.read_text(errors="replace"))
    if isinstance(obj, list):
        if not obj:
            print(f"\n## ml-debug look seed={seed}: {f.name}, 0 records (empty list)")
            return
        picked = sorted(random.sample(range(len(obj)), min(5, len(obj))))
        print(f"\n## ml-debug look seed={seed}: {f.name}, {len(obj)} records, sampled indices {picked}")
        for i in picked:
            print(f"{f.name}[{i}]: {json.dumps(obj[i], ensure_ascii=False)[:800]}")
        i = random.choice(picked)
        s = json.dumps(obj[i], ensure_ascii=False)
        print(f"\n{f.name}[{i}], first 6000 of {len(s)} characters:\n{s[:6000]}")
    else:
        s = json.dumps(obj, ensure_ascii=False, indent=2)
        print(f"\n## ml-debug look: {f.name}, JSON {type(obj).__name__}, first 6000 of {len(s)} characters:\n{s[:6000]}")


def sample_parquet(f: Path, seed: int) -> None:
    try:
        import polars as pl
        df = pl.read_parquet(f)
        n = df.height
        rows = lambda idxs: [df.row(i, named=True) for i in idxs]
    except ImportError:
        try:
            import pyarrow.parquet as pq
            tbl = pq.read_table(f)
            n = tbl.num_rows
            rows = lambda idxs: tbl.take(idxs).to_pylist()
        except ImportError:
            print(f"\n## {f.name}: not sampled (install polars or pyarrow, or print 5 random rows yourself).")
            return
    if n == 0:
        print(f"\n## ml-debug look seed={seed}: {f.name}, 0 rows (empty parquet)")
        return
    picked = sorted(random.sample(range(n), min(5, n)))
    sampled = rows(picked)
    print(f"\n## ml-debug look seed={seed}: {f.name}, {n} rows, sampled indices {picked}")
    for i, r in zip(picked, sampled):
        print(f"{f.name}[{i}]: {str(r)[:800]}")
    idx = random.randrange(len(picked))
    s = str(sampled[idx])
    print(f"\n{f.name}[{picked[idx]}], first 6000 of {len(s)} characters:\n{s[:6000]}")


seed = random.randrange(10**6)
random.seed(seed)
files = [f for p in map(Path, sys.argv[1:]) for f in (sorted(p.iterdir()) if p.is_dir() else [p])]
for f in files:
    if f.is_dir():
        continue
    if f.suffix == ".json":
        sample_json(f, seed)
        continue
    if f.suffix == ".parquet":
        sample_parquet(f, seed)
        continue
    if f.suffix not in DATA | LOG:
        print(f"\n## {f.name}: not sampled. If it holds data, print 5 random rows of it yourself.")
        continue
    lines = f.read_text(errors="replace").splitlines()
    if f.suffix in DATA:
        if not lines:
            print(f"\n## ml-debug look seed={seed}: {f.name}, 0 records (empty)")
            continue
        has_header = f.suffix in {".csv", ".tsv"}
        start = 2 if has_header else 1
        data_count = len(lines) - (1 if has_header else 0)
        if data_count <= 0:
            print(f"\n## ml-debug look seed={seed}: {f.name}, 0 data rows (header only)")
            print(f"{f.name}:1 (header): {lines[0][:800]}")
            continue
        picked = sorted(random.sample(range(start, len(lines) + 1), min(5, data_count)))
        print(f"\n## ml-debug look seed={seed}: {f.name}, {data_count} records, sampled lines {picked}")
        if has_header:
            print(f"{f.name}:1 (header): {lines[0][:800]}")
        for n in picked:
            print(f"{f.name}:{n}: {lines[n - 1][:800]}")
        n = random.choice(picked)
        print(f"\n{f.name}:{n}, first 6000 of {len(lines[n - 1])} characters:\n{lines[n - 1][:6000]}")
    else:
        flagged = [(n, t) for n, t in enumerate(lines, 1) if FLAG.search(t)]
        print(f"\n## ml-debug look: {f.name}, {len(lines)} lines, {len(flagged)} with nan, inf, ERROR, WARN, Traceback, SHOULD or TODO")
        for n, t in [(n, t) for n, t in enumerate(lines, 1) if t.startswith("#")][:40]:
            print(f"{f.name}:{n}: {t[:200]}")
        if len(flagged) <= 20:
            shown = flagged
        else:
            shown = flagged[:10] + [(None, f"... {len(flagged) - 20} more flagged lines omitted ...")] + flagged[-10:]
        for n, t in shown:
            print(t if n is None else f"{f.name}:{n}: {t[:200]}")

print("""
Now record in Phase 1 (Evidence ledger) of your reply:
- for each data file: the seed and the sampled line numbers, then each record that surprised you
  with its file:line, a short quote, and the one thing you did not expect. The script picked the
  records, so do not swap them for better examples. If none surprised you, say so.
- for each log: the line ranges you read out of the total, and each line that surprised you,
  quoted with its number and ending "explained: ..." or "chasing now". The lines above are an
  outline, not the log.""")
