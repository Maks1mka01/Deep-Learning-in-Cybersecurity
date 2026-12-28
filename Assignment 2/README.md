# Assignment 2: CNN for phishing URLs and GRU for log anomalies

Two detectors: a character-level CNN that flags phishing URLs (PhiUSIIL) and a GRU that flags abnormal HDFS
log sequences (Loghub HDFS_v1). In all code 1 = phishing / anomaly and 0 = legitimate / normal.

## Data

The datasets are not in the repository or the zip. Put the files here:

| File | Source | Folder |
|---|---|---|
| `PhiUSIIL_Phishing_URL_Dataset.csv` | https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset | `data/phiusiil/` |
| `Event_traces.csv`, `anomaly_label.csv`, `HDFS.log_templates.csv` | `HDFS_v1.zip`, folder `preprocessed`, https://zenodo.org/records/8196385 | `data/hdfs/` |

## Setup

Python 3.10 or newer (we used 3.14.2), CPU only. From this folder:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run order

Run each notebook top to bottom from the `notebooks` folder.

| Order | Notebook | Writes |
|---|---|---|
| 1 | `notebooks/part1_phishing.ipynb` | `models/url_cnn.pt`, `models/url_baseline.joblib`, `splits/part1_split.npz`, `results/part1_*` |
| 2 | `notebooks/part2_logs.ipynb` | `models/log_rnn.pt`, `models/log_baseline.joblib`, `splits/part2_split.npz`, `results/part2_*` |
| 3 | `notebooks/part3_handover.ipynb` | `redteam/redteam_scored.csv`, `results/test_blocks_20*.csv`, `results/part3_metrics.json` |

Part 1 also reads `redteam/redteam_urls.csv`. The seed is 42 everywhere.

## Scoring new data

```powershell
python predict.py input.csv output.csv
```

The input needs a column `url`, or a column `events` with event IDs such as `E5 E22 E5 E11 E9`. The output has the
same rows plus `score` (0 to 1) and `alert` (0 or 1). Each threshold is stored in the model file and was chosen on validation.

## Files

- `splits/`: split manifests. Part 1 holds row numbers of the CSV, Part 2 holds block IDs.
- `models/`: both networks and both baselines, each with its threshold.
- `results/`: metrics and test scores.
- `redteam/`: our 10 URLs and their scored output. The domains are made up. Never open any URL from this project.
