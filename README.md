# Beyond Morphology

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24762265.svg)](https://doi.org/10.5281/zenodo.24762265)

Code and results for the MSc thesis **"Beyond Morphology: Regional and Structural Side Information for Tree Species
Classification from Proximally Sensed Laser Scanning Data"**, by Danilo Ortelli: MSc in Responsible AI, OPIT, in
collaboration with WSL (Swiss Federal Institute for Forest, Snow and Landscape Research).

The thesis asks whether information that a point cloud does not contain helps a shape-based deep learning model
tell tree species apart:

- **RQ1, regional context:** does adding forest type and country improve classification?
- **RQ2, tree height:** does adding the tree's real height improve classification?

Every comparison is between a shape-only model and the same model with one piece of side information added:
same architecture, data, training settings and validation split, so only the added input changes. Each SimpleView
model is trained with three seeds (42, 1, 2) on the same split and compared seed by seed.

## Results in brief

| Question | Model | Balanced accuracy, mean of 3 seeds | Change |
|---|---|---|---|
| RQ1 | SimpleView, regional subset (27 species): shape only → + forest type and country | 74.9% → 78.3% | +3.4 ± 2.6 points, positive in every seed |
| RQ2 | SimpleView, full dataset (33 species): shape only → + height | 74.8% → 75.0% | +0.1 ± 1.8 points, sign changes across seeds |
| RQ2, check | DetailView, full dataset, 256 px, one run: shape only → + height | 79.1% → 80.2% | +1.1 points at the saved (best-OA) checkpoint of both arms, −1.3 if the shape-only arm is read at its best-BA epoch (81.5%): no reliable gain |

The regional gain falls on species pairs that region can separate. In the regional subset, however, region is
confounded with the source dataset, so the gain cannot yet be attributed to where species actually grow.
Per-seed values and run details are in [`results`](results).

## Repository structure

| Path | Content | Thesis |
|---|---|---|
| `notebooks/00_dataset_analysis` | Dataset description, class imbalance, single-source species, geographic separability of the 351 species pairs, tree height statistics | Chapter 3, Fig. 3.1–3.6 |
| `notebooks/01_full_256` | SimpleView, full dataset, 256 px | Resolution comparison |
| `notebooks/02_full_512_baseline` | SimpleView, full dataset, 512 px, unweighted loss | Baseline of RQ2 |
| `notebooks/03_subset_512_baseline` | SimpleView, regional subset, 512 px; `CLASS_WEIGHTING` selects plain or class-weighted loss | Baseline of RQ1, Fig. 4.1–4.2 |
| `notebooks/04_regional` | SimpleView + forest type and country embeddings | RQ1, Fig. 4.3–4.4 |
| `notebooks/05_height_simpleview` | SimpleView + tree height | RQ2 |
| `notebooks/06_detailview_full_256` | DetailView with and without its height branch (`USE_HEIGHT`) | RQ2 check |
| `results` | Per-run metrics, histories, validation predictions and figures | Tables 4.1–4.6 |
| `figures` | The figures of the thesis, by figure number | |
| `data` | Country, region and forest type of each dataset, joined to the tree metadata by `dataset` | |
| `preprint` | Vector Fig. 2, 4, 5 of the TechRxiv preprint and the script that draws them from the data and `results` | |

## Running the notebooks

The notebooks were run on Kaggle with a GPU (training) and expect Kaggle paths. Each notebook has the same sections:
setup, data, stratified split, point-cloud projections, dataset and dataloaders, model, training utilities,
training, evaluation; the analysis sections follow.

1. Get **FOR-species20K** from [Zenodo](https://zenodo.org/records/13255198) (`dev.zip` and `tree_metadata_dev.csv`),
   and put [`data/dataset_geographic_metadata.csv`](data/dataset_geographic_metadata.csv) (country, region and forest type
   of each of the 16 datasets with geographic metadata, provided by WSL) in the same folder.
2. In the setup cell, set `BASE_DIR` (data) and `OUT_DIR` (checkpoints and outputs), then the experiment flags:
   `TRAIN_SEED` (42, 1 or 2), `CLASS_WEIGHTING` (notebook 03), `USE_HEIGHT` (notebook 06).
   `RUN_MODE = 'train'` trains from scratch, `'resume'` continues from a checkpoint, `'eval'` only evaluates.
3. Run all cells. Two notebooks read the outputs of another one, so run them in order with the same `TRAIN_SEED`
   and `OUT_DIR`:
   - **04** reads the confused-pairs table of **03** (`CLASS_WEIGHTING = True`);
   - **05** reads the per-epoch history of **02**.

**Checkpoint selection.** Notebooks 01, 02 and 06 save the checkpoint with the best overall accuracy, the metric of the
FOR-species20K leaderboard, used to position the baseline against the benchmark. Notebooks 03, 04 and 05 save it on
balanced accuracy, the metric of every comparison in the thesis. Where a comparison involves 02 or 06, balanced accuracy
is read at its best epoch from the training history, for both models alike, so no weights are saved for that epoch.

`00_dataset_analysis` needs only the metadata, except its Section 5 (tree silhouettes), which reads the point clouds.
Training cells are skipped on CPU. Main dependencies are listed in `requirements.txt`.

### What has been tested

Every notebook was run end to end on a synthetic stand-in of the dataset: the real metadata, synthetic point clouds
for a small sample of trees, one epoch, CPU, no pretrained weights. This checks that the notebooks run without errors
and that the hand-offs between them work; it does not reproduce the results, which come from the full Kaggle runs
in `results`. `00_dataset_analysis` uses only the metadata for its numbers, and its run here reproduces the figures
of Chapter 3 (351 pairs, 128 inseparable, η² = 0.52, height-only random forest 7.2% balanced accuracy: 300 trees, no class weighting, stratified five-fold CV without shuffling; 8.7% with shuffled folds).

## External code and data

- **SimpleView / TLSpecies:** the point-cloud projections are taken from [mataln/TLSpecies](https://github.com/mataln/TLSpecies)
  (Allen et al., 2023, *Methods in Ecology and Evolution* 14(7): 1657–1667): notebook 01 clones it, notebooks 02–05
  include a copy of the functions used. The model differs from that reference: a full ResNet-18 pretrained on ImageNet,
  with per-view logits averaged in the shape-only baseline.
- **DetailView:** the model and projections in notebook 06 are adapted from [JulFrey/DetailView](https://github.com/JulFrey/DetailView) (Frey et al.), commit `718d55b`. That code is GPL-3.0, so notebook 06 is too (see License).
- **Data:** FOR-species20K ([Zenodo](https://zenodo.org/records/13255198)) is not redistributed here. When using it, cite
  Puliti et al. (2025), *Benchmarking tree species classification from proximally-sensed laser scanning data:
  introducing the FOR-species20K dataset*, Methods in Ecology and Evolution, https://doi.org/10.1111/2041-210X.14503.

## Citation

See [`CITATION.cff`](CITATION.cff).

## License

The code in this repository is released under the [MIT License](LICENSE), except
`notebooks/06_detailview_full_256/`, which contains code adapted from JulFrey/DetailView and is released under the
[GNU General Public License v3.0](notebooks/06_detailview_full_256/LICENSE).
The FOR-species20K data are not included and remain under the terms set by their authors.
