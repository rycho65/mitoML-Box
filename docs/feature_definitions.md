# Feature definitions

To be completed with the feature extraction implementation (SPEC.md section 6).

Conventions to document here:

- Image axes: arrays are `[row, col]` (y, x), origin top-left.
- Mask semantics: 0 = background; binary masks are split into objects by
  connected components (connectivity to be stated); instance masks keep labels.
- Units: pixels unless a pixel size is supplied.

| Feature | Formula / source | Units | Undefined when |
|---|---|---|---|
| area | pixel count of the object | px² | — |
| circularity | 4π × area / perimeter² | — | perimeter = 0 |
| … | | | |
