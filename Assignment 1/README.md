# Assignment 1: Leakage-free data preparation and MLP-based intrusion detection

Binary intrusion detection on CIC-IDS2017 (BENIGN = 0, any attack = 1): data audit, leakage-free cleaning and
splits, logistic regression and gradient boosting baselines, an MLP in PyTorch, evaluation on an untouched test
set and a leakage experiment.

## Data

The dataset is not in this repository (course rule). To get it:

1. Download `MachineLearningCSV.zip` and `MachineLearningCSV.md5` from the official CIC-IDS2017 page (folder `CIC-IDS-2017/CSVs`).
2. Check the archive. Both lines must show the same hash (`4f83860afbf29cac8163854095bf6cf7`):

   ```powershell
   Get-Content MachineLearningCSV.md5
   (Get-FileHash -Algorithm MD5 MachineLearningCSV.zip).Hash.ToLower()
   ```

3. Unzip it into this folder, so the eight CSV files end up in `Assignment 1/MachineLearningCVE/`. Git ignores that folder.

The full data is used (2,830,743 rows); nothing is subsampled except the hyperparameter search in Task 3.

## Setup

From the repository root (Python 3.10 or newer; versions are pinned in `requirements.txt`):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
jupyter notebook
```

## Run order

Run the notebooks in this order, each top to bottom. Every notebook reads what the previous ones saved.

| Notebook | Task | Reads | Writes | Run time* |
|---|---|---|---|---|
| `notebooks/01_audit.ipynb` | 1. Data audit | raw CSVs | nothing | ~2 min |
| `notebooks/02_clean_split.ipynb` | 2. Cleaning and leakage-free splits | raw CSVs | `splits/split_manifest.npz`, `data/processed/` | ~3 min |
| `notebooks/03_baselines.ipynb` | 3. Logistic regression and gradient boosting | `data/processed/` | `models/logreg.joblib`, `models/hgb.joblib`, `models/baselines_summary.json` | ~5 min |
| `notebooks/04_mlp.ipynb` | 4. MLP in PyTorch, 3 seeds | `data/processed/` | `models/mlp_seed*.pt`, `models/mlp_summary.json` | ~21 min |
| `notebooks/05_evaluation.ipynb` | 5. Evaluation on the test set | all of the above | `results/clean_metrics.json` | ~1 min |
| `notebooks/06_leakage.ipynb` | 6. Leakage experiment (naive pipeline) | raw CSVs, `results/clean_metrics.json` | `results/naive_metrics.json` | ~5 min |

\* measured on the hardware listed below.

`data/processed/` and the model files (`*.joblib`, `*.pt`) are ignored by git because of their size; running the
notebooks in order rebuilds them. `splits/split_manifest.npz` is committed: it holds the raw row numbers of the
train, validation and test sets, so anyone with the same CSVs gets the same splits.

Shared loading code is in `src/dlc_data.py`.

To run a notebook top to bottom from the command line (from `Assignment 1/notebooks`):

```powershell
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=7200 02_clean_split.ipynb
```

## Seeds

`SEED = 42` for Python `random`, NumPy, PyTorch, the splits and `random_state` in scikit-learn.
The MLP is trained with seeds 42, 43 and 44.

## Hardware

Intel Core i3-1315U (8 logical CPUs, no GPU), 7.7 GB RAM, Windows 11, Python 3.14.2, PyTorch 2.16.0 (CPU).
