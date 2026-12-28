"""Score new URLs or HDFS event sequences with the saved models.

    python predict.py input.csv output.csv

The input needs a column `url` (character CNN) or a column `events` (GRU, "E5 E22 E5 ...").
The output has the same rows plus `score` (0 to 1) and `alert` (0 or 1).
URLs are treated as strings only and are never opened.
"""
import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.nn.utils.rnn import pack_padded_sequence

MODELS = Path(__file__).resolve().parent / "models"


class CharCNN(nn.Module):
    """Same class as in part1_phishing.ipynb."""

    def __init__(self, vocab, emb=32, filters=128, kernel=5, dropout=0.3):
        super().__init__()
        self.emb = nn.Embedding(vocab, emb, padding_idx=0)
        self.conv = nn.Conv1d(emb, filters, kernel_size=kernel)
        self.drop = nn.Dropout(dropout)
        self.out = nn.Linear(filters, 1)

    def forward(self, x):
        h = torch.relu(self.conv(self.emb(x).transpose(1, 2))).max(dim=2).values
        return self.out(self.drop(h)).squeeze(1)


class LogRNN(nn.Module):
    """Same class as in part2_logs.ipynb."""

    def __init__(self, vocab, emb=16, hidden=64, cell="GRU"):
        super().__init__()
        self.emb = nn.Embedding(vocab, emb, padding_idx=0)
        self.rnn = getattr(nn, cell)(emb, hidden, batch_first=True)
        self.out = nn.Linear(hidden, 1)

    def forward(self, x, lengths):
        packed = pack_padded_sequence(self.emb(x), lengths, batch_first=True, enforce_sorted=False)
        _, h = self.rnn(packed)
        if isinstance(h, tuple):
            h = h[0]
        return self.out(h[-1]).squeeze(1)


def encode(tokens, vocab, L):
    """Lists of tokens -> padded index matrix (0 = padding, 1 = unknown) and the real lengths."""
    X = np.zeros((len(tokens), L), dtype=np.int64)
    lengths = np.zeros(len(tokens), dtype=np.int64)
    for i, seq in enumerate(tokens):
        ids = [vocab.get(t, 1) for t in seq[:L]]
        X[i, :len(ids)] = ids
        lengths[i] = len(ids)
    return torch.from_numpy(X), torch.from_numpy(lengths)


@torch.no_grad()
def score(kind, values, batch=2048):
    """Return (scores, threshold) for a list of strings; kind is "url" or "events"."""
    ckpt = torch.load(MODELS / ("url_cnn.pt" if kind == "url" else "log_rnn.pt"), weights_only=True)
    model = (CharCNN if kind == "url" else LogRNN)(**ckpt["config"])
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    tokens = [list(v) if kind == "url" else re.findall(r"E\d+", v) for v in values]
    empty = [i for i, t in enumerate(tokens) if not t]
    if empty:
        raise SystemExit(f"error: empty {kind} value in data row(s) {[i + 1 for i in empty[:10]]}")
    X, lengths = encode(tokens, ckpt["vocab"], ckpt["L"])
    out = []
    for i in range(0, len(X), batch):
        x = X[i:i + batch]
        out.append(model(x) if kind == "url" else model(x, lengths[i:i + batch]))
    return torch.sigmoid(torch.cat(out).double()).numpy(), ckpt["threshold"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("output")
    args = ap.parse_args()

    df = pd.read_csv(args.input, encoding="utf-8-sig", keep_default_na=False)
    names = {c.strip().lower(): c for c in df.columns}
    kind = "url" if "url" in names else "events" if "events" in names else None
    if kind is None:
        raise SystemExit(f"error: need a column 'url' or 'events', found {list(df.columns)}")
    if df.empty:
        raise SystemExit("error: the input has no rows")

    s, thr = score(kind, df[names[kind]].astype(str).str.strip().tolist())
    df["score"] = s.round(6)
    df["alert"] = (s >= thr).astype(int)          # decided on the unrounded score
    df.to_csv(args.output, index=False, encoding="utf-8")
    print(f"{len(df)} rows, column '{kind}', threshold {thr:.4f}, alerts {df.alert.sum()} -> {args.output}")


if __name__ == "__main__":
    main()
