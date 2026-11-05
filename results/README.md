# Results

Outputs of the runs reported in the thesis, one folder per notebook and one subfolder per training seed.
All runs of a track share the same validation split (`SPLIT_SEED = 42`); the seed changes only the initial weights,
the order of the examples and the augmentation.

| Folder | Notebook | Model | Seeds |
|---|---|---|---|
| `01_full_256` | 01 | SimpleView, full dataset (33 species), 256 px | 42 |
| `02_full_512_baseline` | 02 | SimpleView, full dataset, 512 px, unweighted loss | 42, 1, 2 |
| `03a_subset_plain` | 03 (`CLASS_WEIGHTING = False`) | SimpleView, regional subset (27 species) | 42 |
| `03b_subset_weighted` | 03 (`CLASS_WEIGHTING = True`) | SimpleView, regional subset: baseline of RQ1 | 42, 1, 2 |
| `04_regional` | 04 | SimpleView + forest type and country | 42, 1, 2 |
| `05_height_simpleview` | 05 | SimpleView + tree height, full dataset | 42, 1, 2 |
| `06_detailview_full_256` | 06 | DetailView with and without height, 256 px | 42 |
| `07_height_statistics` | 00 (Section 8) | η² of height by species, height-only random forest | — |
| `99_summary` | — | Consolidated tables | — |

The figures of the thesis are in [`../figures`](../figures), named by figure number.

## Files in each seed folder

| File | Content |
|---|---|
| `history.csv` | Full per-epoch log (seeds 1 and 2) |
| `history_TRUNCATED_at_best_epoch.csv` | Seed 42 only: the log stored inside the checkpoint, which **stops at the saved epoch**, not at the end of training |
| `metrics_at_saved_checkpoint.csv` | Overall accuracy, balanced accuracy, precision and F1 of the saved checkpoint |
| `val_preds.csv` | Prediction for every validation tree (`treeID`, `true`, `pred`) |
| `learning_curves.png`, `confusion_matrix.png` | Figures of the run |
| `confused_pairs_separability.csv` | Directed species pairs with confusion %, geographic separability, smallest sample size and smallest number of datasets. Seed 42 lists all 702 pairs (zeros included); seeds 1–2 list confused pairs only and add `n_trees` |
| `confusion_matrix_pct.csv` | Seed 42 only: row-normalised confusion matrix |
| `species_metrics.csv` | `04_regional/seed2` only: per-species recall, precision and F1 |

Seed 42 runs were made before the seed-run version of the notebooks, so they have no `val_preds.csv` and their
history is the truncated one stored in the checkpoint.

## Checkpoint criteria

- **01, 02** and **DetailView** save the best **overall-accuracy** checkpoint.
- **03, 04, 05** save the best **balanced-accuracy** checkpoint.
- Height comparison (SimpleView): both models are read at their best balanced-accuracy epoch, so for 02 the value
  comes from `history`, not from `metrics_at_saved_checkpoint`.

## Key results (validation split)

| Model | Seed 42 | Seed 1 | Seed 2 | Mean ± SD |
|---|---|---|---|---|
| Subset, class-weighted, balanced accuracy | 0.748 | 0.729 | 0.769 | 0.749 ± 0.020 |
| Regional, balanced accuracy | 0.784 | 0.789 | 0.776 | 0.783 ± 0.006 |
| **Regional gain (paired, points)** | +3.6 | +6.0 | +0.8 | **+3.4 ± 2.6** |
| Errors on inseparable pairs, baseline → regional | 85.7 → 95.3 % | 86.6 → 97.1 % | 84.6 → 93.2 % | 85.6 → 95.2 % |
| Full 512 baseline, balanced accuracy at best-balanced-accuracy epoch | 0.752 | 0.736 | 0.758 | 0.749 ± 0.011 |
| Height (SimpleView), balanced accuracy | 0.739 | 0.758 | 0.752 | 0.750 ± 0.010 |
| **Height gain (paired, points)** | −1.3 | +2.2 | −0.6 | **+0.1 ± 1.9** |

Full table: `99_summary/results_by_model_and_seed.csv`.

## DetailView

- Checkpoint saved on best overall accuracy, class-weighted loss, 15 epochs, patience 3.
- **Without height**: trained to epoch 12, then resumed for epochs 13–15; epoch 13 improved overall accuracy and
  replaced the checkpoint (0.794 overall / 0.791 balanced). The best balanced accuracy, 0.815, was reached at epoch 12.
  On resume the learning-rate scheduler was not reloaded.
- **With height**: checkpoint at epoch 14 (0.799 / 0.802); the stored history stops at epoch 14.
- At the saved checkpoints the difference is +0.5 overall and +1.1 balanced accuracy; at the best balanced-accuracy
  epoch it is −1.3. The sign depends on the epoch read, which is why the thesis treats this single run as a check,
  not as evidence.

## Notes

- `01_full_256/seed42/confusion_matrix.png`: the title says 27 species, the matrix shows all 33.
- `04_regional/seed2/species_metrics.csv` was exported by notebook 04 under a misleading name
  (`subset_baseline_species_metrics.csv`); it is the regional model of seed 2.
- Model checkpoints (`*.pth`, about 130 MB each) are not included.
