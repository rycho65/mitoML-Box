# Project requirements — Microscopy Analysis Studio

## 1. Objective

Build a tightly scoped, local-first web application for a microscopy research lab. A researcher supplies raw images, matching segmentation masks and optionally a CSV manifest containing grades or other metadata. The application extracts numerical features, recognizes experimental structure encoded in filenames and folders, and provides a reusable, interactive analysis and figure-generation workflow without requiring Python code from the researcher.

Primary analyses: (1) feature-versus-grade/metadata exploration, (2) PCA, including feature-versus-PC1/PC2 diagnostics, and (3) logistic regression. Figure export is a core feature, not an afterthought. This is not a segmentation model, general-purpose AutoML platform, data warehouse or clinical decision system.

## 2. MVP stack and deployment

- Python 3.11, 3.12 or 3.13 (owner decision: 3.13 added because it is the owner's installed version); document the tested versions.
- Streamlit for UI; Pandas, NumPy, SciPy, scikit-image and tifffile/Pillow as appropriate; scikit-learn for modeling; Plotly for interactive plots and Matplotlib for static publication-ready exports; pytest and Ruff.
- Local filesystem for original datasets, extracted tables, parsing templates and saved runs. No external database or LLM API. Use pathlib and configurable storage roots.
- Local lab computer or trusted lab server is the default. A simple local command (`streamlit run app.py`) must work after dependency installation. Document optional LAN access and the need for institution-approved access controls before sharing. No public unauthenticated deployment or real lab data in agent cloud environments. Render is optional future deployment, not local hosting; persistent storage, upload limits, memory and access controls would need separate configuration.
- Keep dependencies modest and pin or lock tested versions. Provide a README and reproducible setup instructions.

## 3. User workflow

1. Select existing data directories on the host or upload raw images and masks (separate folders/ZIPs or a combined archive); optionally provide a manifest CSV.
2. Review suggested raw/mask pairs, detected metadata, conflicts, missing files and sample counts. Confirm or correct the mapping before processing.
3. Extract and cache features; preview images/mask overlays and the resulting table. Choose object-level or image/sample-level analysis.
4. Select features, subset/filter data and select metadata for grouping, plotting or prediction.
5. Open Feature Explorer, PCA or Logistic Regression; configure and explicitly run the analysis. Inspect interactive figures and numerical results.
6. Export figures and their underlying tables, and save the run configuration for reproducibility.

Use clear navigation: Dataset & QC, Features, Feature Explorer, PCA, Logistic Regression, Saved Runs. Reuse the active dataset and shared analysis settings where sensible. Do not retrain a model on every minor plot styling change.

## 4. Data ingestion and validation

### 4.1 Inputs

- Raw images and corresponding segmentation masks. MVP supports 2D grayscale TIFF and PNG, including 8-bit and 16-bit raw intensity values. Support other formats only if validated. Multi-page TIFF, RGB/multichannel, z-stacks or time stacks must be explicitly rejected with a useful message unless an unambiguous axis/plane selection is implemented. Never silently flatten or select a plane.
- Binary masks and instance-labeled integer masks. User must confirm mask interpretation; background is zero. Binary masks use documented connected-component connectivity. Instance masks preserve label identity (do not infer physical tracking). Validate dimensions and nonnegative integer labels. Empty masks and corrupt files are flagged, not silently ignored.
- Optional CSV manifest. Columns can include sample ID, experiment, replicate, timepoint, cell ID, grade, condition, treatment or arbitrary relevant metadata. Grades are user-supplied, never inferred from an unlabeled image.
- Server-local directories are preferred for very large datasets; a browser upload is a separate path that copies data to the host. Support batch archive ingestion without requiring one upload per image. Provide progress, file counts, configurable size limits and a clear error if limits are exceeded.

### 4.2 Pairing and quality control

Pair each raw image with one matching mask using relative path identity and recognized/configurable mask suffixes (`_mask`, `_seg`, `_label`, `_labels`, `_segmentation`) and raw suffixes when needed. Support separate mirrored directory roots and a combined directory. Use full relative paths or confirmed composite metadata keys; do not assume basename uniqueness. If multiple channels share one mask, require an explicit supported mapping or reject it in MVP.

Show pairs, unpaired inputs, duplicates, ambiguities, mismatched dimensions, empty masks, unsupported files and processing failures. Require resolution or explicit, logged exclusions before analysis. Allow preview of representative raw/mask overlays to catch mispairing visually.

Secure ingestion: restrict server paths to configured dataset roots; reject path traversal, unsafe archive entries/symlinks, oversized decompression and unsupported content. Keep originals read-only and store generated files separately. Do not use executable pickle files from uploads. Never send data to external services.

## 5. Intelligent metadata inference (core requirement)

### 5.1 Infer structure automatically

Infer reusable categorical/hierarchical fields from both directory names and filename tokens using deterministic parsing, regex, delimiter/token analysis and repeated-pattern discovery. No LLM is required. Provide recognized defaults for:

- `exp4`, `experiment_04`, `exp-04` → experiment
- `t0`, `t1`, `timepoint_2` → timepoint index; `24h` → time value plus unit, not automatically equivalent to index 24
- `rep1`, `replicate_2` → replicate
- `cell01`, `cell_002` → cell ID
- `fov03`, `field_3` → field of view
- treatment/condition tokens (e.g. `control`, `FINO2`), channel and sample tokens when recognized or confirmed by the researcher

Example paths:

```text
raw/exp4/t0/cell01.tif
raw/exp4/t1/cell01.tif
raw/exp4/t2/cell01.tif
raw/exp5/t0/cell01.tif
masks/exp4/t0/cell01_mask.tif
masks/exp4/t1/cell01_mask.tif
masks/exp4/t2/cell01_mask.tif
masks/exp5/t0/cell01_mask.tif
```

Expected metadata after pairing (illustrative normalized IDs):

| sample_id | experiment | timepoint | cell_id |
|---|---|---:|---|
| exp4/t0/cell01 | exp4 | 0 | cell01 |
| exp4/t1/cell01 | exp4 | 1 | cell01 |
| exp4/t2/cell01 | exp4 | 2 | cell01 |
| exp5/t0/cell01 | exp5 | 0 | cell01 |

Support equivalent flat names such as `exp4_t1_cell01.tif`. Preserve original filenames/paths and raw tokens. Normalize only using documented or confirmed rules; flag any resulting identity collisions. Do not infer a biological replicate or longitudinal track solely from a repeated basename. Do not confuse experiment ID with treatment or grade.

### 5.2 Review and correct inference

Display proposed metadata columns, unique values, sample counts, unrecognized tokens, ambiguity warnings and a preview of the full mapping. Allow the researcher to rename fields, correct values, ignore tokens, assign directory levels, and define custom named-group regex patterns. Save/reuse confirmed parsing templates. For unknown naming schemes, generic directory-level/token columns are acceptable suggestions; semantic labels require confirmation.

Provide stable unique image/sample keys; include object IDs when applicable. Preserve metadata provenance (inferred, manifest, manual correction). Export the generated metadata as CSV. A manifest must not be required for PCA or unlabeled feature analysis.

### 5.3 Manifest integration

Allow explicit join keys (single or composite) and manifest granularity (experiment, replicate, cell, image/timepoint). Show expected cardinality, unmatched keys on both sides, duplicate keys and conflicting values before accepting a join. A many-images-to-one-experiment row join is valid if intentionally selected; reject unintended many-to-many joins. Preserve the original table and require explicit conflict resolution rather than silently overwriting metadata. Allow missing grades for descriptive plots/PCA, but exclude or resolve missing targets explicitly for supervised evaluation.

All accepted metadata fields must be available for filtering, coloring, grouping, faceting, target selection (appropriate types only), and group-aware splitting. Experiments/timepoints are metadata, not model input features by default.

## 6. Feature extraction and unified data model

Use raw intensities inside the corresponding mask. Preserve original pixel intensities (do not convert 16-bit data to 8-bit). Document all formulas, units, connectivity and handling of undefined values. Report pixel units unless valid calibration is explicitly supplied. Use established scikit-image functions where appropriate.

MVP object-level features:

| Category | Features |
|---|---|
| Size and morphology | area, perimeter, major/minor axis lengths, eccentricity, solidity, extent, equivalent diameter, aspect ratio, circularity, orientation |
| Intensity | mean, median, standard deviation, minimum, maximum |

Use circularity = 4π × area / perimeter² and explicitly handle zero/undefined denominators. Document the orientation convention and units. Do not silently clip invalid feature values or turn missing measurements into zeros. Texture, skeleton/branch measurements, fractal features and 3D analysis are optional extensions, not MVP.

MVP sample/image-level features: object count and documented aggregates (at least mean and median of selected object features), plus total mask area. Do not treat the mean object area as the total area. Preserve one row per selected unit; distinguish independent biological units, image observations and segmented objects. Provide object and image/sample tables separately.

Construct the canonical analytical table with stable identifiers, provenance, confirmed metadata and numerical features. Example columns: `sample_id`, `object_id` (object-level), `experiment`, `replicate`, `cell_id`, `timepoint`, `grade`, `area`, `eccentricity`, `mean_intensity`, etc. Keep feature and metadata column roles explicit. Avoid collisions between user metadata and reserved columns.

Extract incrementally rather than loading an entire image corpus into memory. Cache derived feature tables on disk using source fingerprints and extraction settings/version. Reuse features when the manifest or plot settings change; invalidate affected cached features if raw images, masks or feature settings change. Expose extraction progress, failures and a CSV export. Use synthetic fixtures to verify counts, areas and intensity statistics independently.

## 7. Shared analysis controls

- Choose the unit of analysis (default image/sample-level; object-level clearly labeled).
- Select any subset of numerical features, filter by metadata, and view the actual cohort size, number of biological groups and exclusions.
- Inspect missing, nonfinite and constant features; make the handling explicit. For the MVP, complete-case analysis or a documented median imputation option is sufficient. Supervised imputation/scaling must be fitted on training folds only. Do not silently include identifiers, grades, treatment labels or other target-derived information as predictors.
- Standardize by default for PCA and logistic regression; allow disabling with clear explanation. Expose random seeds for stochastic operations.
- Shared filtering and selection should be reproducible and saved in a run configuration. Color/shape/facet controls must not change a fitted model unless the actual analysis subset changes and a new run is requested.

## 8. Feature Explorer (analysis module 1)

Explore the extracted features directly against grades or any confirmed metadata, without training a model.

Required:

- One or several feature selections and a grouping/x-axis metadata selector.
- Categorical/ordinal grade: boxplot and jittered individual points, with optional violin plot and group counts. Preserve meaningful ordinal ordering where specified.
- Numeric grade or time: scatterplot, optional trend line, and Pearson/Spearman correlation where appropriate. Clearly state sample count and missing-value handling.
- Feature distributions (histograms) and feature-feature correlation heatmap.
- Group-level descriptive statistics (n, mean, median, standard deviation and IQR where defined).
- Faceted or multi-feature output and underlying plotted-data export.

Avoid presenting object-level counts as independent biological replicates. Do not add automatic hypothesis testing or causal claims to the MVP. Repeated observations are descriptive unless an appropriate statistical model is later implemented.

## 9. PCA (analysis module 2)

### 9.1 Fit and visualize

Fit scikit-learn PCA to selected numeric features after explicit preprocessing. No labels are required. Validate component count against samples/features and handle insufficient rank or zero total variance gracefully. Provide:

- PC1 vs PC2 scatterplot, plus any available component pair; color/shape/facet by experiment, grade, treatment, timepoint or other accepted metadata. Offer a one-component view if PC2 is unavailable.
- Scree plot, per-component explained variance ratio and cumulative explained variance.
- Component scores table with sample IDs and metadata; export original feature values and scores for plotted observations.
- Optional biplot only with explicitly documented score/loading scaling; it is not required to ship the MVP.

### 9.2 Feature relationships to PC1 and PC2 (core requirement)

For each selected component, provide all of the following, not just a PCA scatterplot:

1. Signed component coefficients: `pca.components_[k, j]` (eigenvector weights), shown as a signed bar chart and matrix.
2. Relative squared coefficient contributions: `100 * weight[j]**2 / sum(weight**2)`, reported as percentages summing to 100% for each component. Label these as contributions to the component direction, not independent percentages of total dataset variance.
3. Feature-component Pearson correlations: correlation between each feature and the fitted component scores over the same observations, shown in a heatmap. Mark undefined values for constant features; document which feature representation is used.
4. Select any feature and PC1, PC2 or another available component; plot original feature values versus component scores, optionally color by grade, experiment or timepoint. Also report Pearson/Spearman correlations and sample counts where valid.
5. Export signed coefficients, contributions, correlations, scores, eigenvalues and explained variance ratios separately.

Explain that the explained variance ratio is a property of the entire principal component; PCA coefficient signs may flip without changing the underlying solution. Do not interpret high feature-PC correlations as causal effects or claim that weights are independent variance decompositions of the original features.

### 9.3 Experimental and longitudinal structure

Allow grouping and coloring by all confirmed metadata, including inferred experiment and timepoint. Use the same fitted PCA transformation for groups/timepoints being compared. Optionally connect repeated observations by a user-confirmed tracking key, sorting by valid timepoint; do not connect unrelated objects or imply tracking from labels alone. If identity is unconfirmed, show grouped points without trajectories. Basic grouping is required; connecting trajectories may be deferred if necessary.

## 10. Logistic regression (analysis module 3)

Use scikit-learn LogisticRegression. Support binary and multiclass categorical targets; require explicit mapping when grades are ordinal or when the user wishes to create a binary contrast. Ordinary multiclass logistic regression treats categories as nominal, not ordinal. Do not silently dichotomize numeric grades or treat continuous outcomes as classification.

Inputs: selected features, target, optional explicit class mapping/positive class, group column, train/test fraction, seed, regularization strength C, class weighting and number of CV folds (default 5 when feasible).

Evaluation requirements:

- Hold out test data before learning preprocessing or fitting the estimator. Use a scikit-learn pipeline with optional imputation/scaling inside each fold. Do not use test data for tuning or selecting features based on test performance.
- For repeated samples/patches/cells/timepoints, require a user-confirmed grouping key at the appropriate biological level. Prefer grouped splitting and grouped CV (stratified group folds where feasible). Verify disjoint groups and required class coverage. Warn and block if valid evaluation is infeasible; do not silently fall back to random row splitting. Permit ordinary stratified splitting only for confirmed independent observations.
- Report class counts, group counts, split sizes, selected features, evaluation design and dropped rows. No invented scores or metrics when classes are absent.
- Provide held-out confusion matrix, accuracy, balanced accuracy, precision, recall, F1, ROC and AUROC, precision-recall curves when valid, coefficient plots and per-sample predicted probabilities. For multiclass, label the averaging scheme and per-class one-vs-rest curves; state the positive class for binary outputs. Report CV fold metrics and variability separately from held-out metrics.
- Export predictions with IDs, class probabilities, coefficients/intercepts, metrics and split/fold membership. Coefficients must be labeled by class and scaling. Warn about correlated features and avoid causal or clinical claims.
- No automated hyperparameter search, model zoo, neural network training or inference deployment in MVP.

## 11. Figures and exports

Provide consistent figure controls where appropriate: title, axes, palette, labels, marker size/opacity, legend, figure dimensions and group selection. Keep defaults sensible and publication-friendly. Interactive Plotly charts may use Matplotlib equivalents for static output, provided both plot the same data and semantics.

Required exports: PNG (default 300 DPI), SVG and PDF for core figures; CSV for underlying plotted data and numerical results. Export downloads must have sensible names and never overwrite original inputs. Save a JSON run/figure configuration including filters, chosen features, metadata, parameters and styling. Use meaningful axis labels and units, counts, legends and accessible palettes. Multi-panel figure composition is optional after standalone figure exports are complete.

## 12. Storage and reproducibility

Keep raw data immutable; store extracted features, confirmed metadata, parsing templates and run outputs under a configurable local data directory ignored by Git. Each explicit analysis run receives a unique ID and records dataset fingerprint, input/extraction configuration, sample IDs/cohort, features, preprocessing, seed, algorithm settings, package versions, metrics and generated outputs. Save manifests/join settings and manual corrections. Store run configuration as JSON and tables as CSV or Parquet. Provide basic listing/reopening of saved results, and enough information to rerun them. Avoid loading untrusted serialized estimator objects. Document memory/disk limitations and cleanup procedures.

## 13. Suggested repository structure

```text
CLAUDE.md
SPEC.md
README.md
PLAN.md
app.py
pages/                 # Streamlit screens
core/
  ingestion.py
  metadata.py
  features.py
  preprocessing.py
  exploratory.py
  pca.py
  logistic.py
  plotting.py
  storage.py
tests/
  fixtures/            # synthetic only
  unit/
  integration/
scripts/               # setup and fixture generation
requirements.txt
.gitignore
HANDOFF.md             # written at implementation completion
```

Adjust structure to existing repository where justified. Core computation must be importable and testable without starting Streamlit. Use type hints for important interfaces, clear docstrings and concise errors.

## 14. Acceptance tests and definition of done

The MVP is ready for independent QA only when the following are implemented and exercised, or explicitly reported as incomplete:

- A fresh install starts the Streamlit app using documented commands.
- A synthetic dataset with nested `exp4/t0`, `exp4/t1`, `exp5/t0` directories and repeated `cell01` basenames ingests without collisions; raw/mask matches are correct. Flat filenames also parse; ambiguous pairs are blocked. Malicious archive paths cannot escape the data root.
- A researcher can confirm/edit inferred experiment/timepoint fields and use them to color a PCA plot. A manifest-free run works. A grade manifest joins at the confirmed granularity; duplicate/many-to-many joins are detected.
- Synthetic masks with known area, object count and intensity statistics yield expected results; invalid/empty masks and dimensional mismatch are handled explicitly. Object/sample aggregation and cache invalidation work.
- Feature-vs-grade plots and underlying data exports match selected features/metadata; numeric and ordinal grades are handled distinctly.
- PCA diagnostics agree with a known small numerical example (scores up to sign, variance ratios, component coefficients); relative squared contributions sum to 100%; feature-PC scatterplots match the score table. Changing color alone does not refit PCA.
- Logistic regression runs on a synthetic classification dataset with valid group/class structure. Tests verify split/fold group disjointness, preprocessing fitted only on training data, valid prediction/metric outputs and graceful handling of infeasible splits.
- At least one core plot from each analysis exports successfully in PNG/SVG/PDF with matching data CSV. A saved run can be reopened with correct metadata/configuration.
- Baseline tests and lint run; README explains usage, supported inputs, feature definitions and scientific limitations. `HANDOFF.md` truthfully records status and remaining work.

## 15. Explicitly out of scope

Segmentation training/inference, automatic object tracking, arbitrary notebook/code execution, LLM analysis agents, user accounts or public multi-tenant hosting, remote dataset synchronization, cloud job queues, deep learning, automated scientific conclusions, generalized format support, and advanced statistical modeling. Do not add these to the MVP. If the actual lab's formats/feature definitions differ from the assumptions above, expose the mismatch rather than silently changing the scientific interpretation.
