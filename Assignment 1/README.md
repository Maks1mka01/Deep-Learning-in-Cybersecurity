# Assignment 1: Leakage-free data preparation and MLP-based intrusion detection

## Data

The dataset is not in this repository (course rule). To get it:

1. Download `MachineLearningCSV.zip` and `MachineLearningCSV.md5` from the official CIC-IDS2017 page (folder `CIC-IDS-2017/CSVs`).
2. Check the archive. Both lines must show the same hash (`4f83860afbf29cac8163854095bf6cf7`):

   ```powershell
   Get-Content MachineLearningCSV.md5
   (Get-FileHash -Algorithm MD5 MachineLearningCSV.zip).Hash.ToLower()
   ```

3. Unzip it into this folder, so the CSV files end up in `Assignment 1/MachineLearningCVE/`. Git ignores that folder.

## Setup

From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
jupyter notebook
```

## Run order

| Notebook | Task |
|---|---|
| `notebooks/01_audit.ipynb` | Task 1: data audit |

More notebooks will be added for Tasks 2 to 6.

## Seeds

`SEED = 42` for Python `random`, NumPy, PyTorch, and `random_state` in scikit-learn.

## Hardware and run time

To be filled in after the final run.
