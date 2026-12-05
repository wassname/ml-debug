default:
  @just --list

parts-selftest:
  CUDA_VISIBLE_DEVICES= python3 skills/ml-debug-pinn/scripts/parts.py
