default:
  @just --list

audit:
  python3 scripts/audit.py --self-test .

parts-selftest:
  CUDA_VISIBLE_DEVICES= python3 scripts/parts.py
