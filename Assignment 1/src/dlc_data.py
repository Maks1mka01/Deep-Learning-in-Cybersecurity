"""Shared data loading for Assignment 1 (CIC-IDS2017, MachineLearningCVE CSVs)."""
from pathlib import Path

import numpy as np
import pandas as pd

# One short name per capture session, in chronological order.
FILE_TO_DAY = {
    "Monday-WorkingHours.pcap_ISCX.csv": "Mon",
    "Tuesday-WorkingHours.pcap_ISCX.csv": "Tue",
    "Wednesday-workingHours.pcap_ISCX.csv": "Wed",
    "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv": "Thu-AM-WebAttacks",
    "Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv": "Thu-PM-Infiltration",
    "Friday-WorkingHours-Morning.pcap_ISCX.csv": "Fri-AM-Bot",
    "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv": "Fri-PM-PortScan",
    "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv": "Fri-PM-DDoS",
}
DAY_ORDER = list(FILE_TO_DAY.values())

LABEL_COL = "Label"
DAY_COL = "day"


def load_raw(data_dir):
    """Load all eight CSV files without changing any values.

    Column names are stripped of spaces, every feature is read as float32,
    the label stays a string and a categorical `day` column records the source file.
    """
    data_dir = Path(data_dir)
    frames = []
    for fname, day in FILE_TO_DAY.items():
        path = data_dir / fname
        header = pd.read_csv(path, nrows=0, encoding="utf-8").columns
        dtypes = {c: (str if c.strip() == LABEL_COL else np.float32) for c in header}
        part = pd.read_csv(path, dtype=dtypes, encoding="utf-8")
        part.columns = [c.strip() for c in part.columns]
        part[DAY_COL] = day
        frames.append(part)
    df = pd.concat(frames, ignore_index=True)
    df[DAY_COL] = pd.Categorical(df[DAY_COL], categories=DAY_ORDER, ordered=True)
    return df


def feature_columns(df):
    """All columns except the label, the day and any helper columns."""
    return [c for c in df.columns if c not in (LABEL_COL, DAY_COL, "Label_orig", "y")]
