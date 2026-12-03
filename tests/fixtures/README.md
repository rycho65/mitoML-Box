# Test fixtures

Synthetic data only — never real lab images.

Generate a small nested dataset (`raw/exp4/t0/cell01.tif`, `masks/...`) with:

```bash
python scripts/make_synthetic_dataset.py --out data/datasets/synthetic
```

(The generator is a stub for now.) Unit tests create their own data in
pytest's `tmp_path` instead of committing binary files here.
