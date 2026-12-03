"""Generate a small synthetic microscopy dataset with known ground truth.

Planned layout (SPEC.md section 14):

    <out>/raw/exp4/t0/cell01.tif      <out>/masks/exp4/t0/cell01_mask.tif
    <out>/raw/exp4/t1/cell01.tif      <out>/masks/exp4/t1/cell01_mask.tif
    <out>/raw/exp4/t2/cell01.tif      <out>/masks/exp4/t2/cell01_mask.tif
    <out>/raw/exp5/t0/cell01.tif      <out>/masks/exp5/t0/cell01_mask.tif
    <out>/manifest.csv

Objects are rectangles/discs with known area and constant intensity so that
feature values can be checked by hand.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=0)
    parser.parse_args()
    raise SystemExit("Not implemented yet.")


if __name__ == "__main__":
    main()
