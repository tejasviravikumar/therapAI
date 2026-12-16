"""Strict reader for split text files; rows must be text + one recognized label."""
import csv
from pathlib import Path
from app.ml.preprocessing import tokenize

LABELS = ["joy", "sadness", "anger", "fear", "love", "surprise"]


def read_split(path: Path):
    if not path.is_file():
        raise FileNotFoundError(f"Missing dataset split: {path}. Place the original split here.")
    rows = [line for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    if not rows:
        raise ValueError(f"Dataset split is empty: {path}")
    candidates = []
    for delimiter in ("\t", ";", ",", "|"):
        parsed = list(csv.reader(rows, delimiter=delimiter, quotechar='"'))
        valid = [row for row in parsed if len(row) >= 2 and row[-1].strip().casefold() in LABELS]
        if len(valid) == len(rows):
            candidates.append((delimiter, valid))
    if len(candidates) != 1:
        raise ValueError(f"Could not unambiguously infer delimiter/label column in {path}; expected one of tab, semicolon, comma, or pipe with emotion label last")
    delimiter, parsed = candidates[0]
    samples = [(delimiter.join(row[:-1]).strip(), row[-1].strip().casefold()) for row in parsed]
    return samples


def build_vocabulary(training, limit=20000):
    from collections import Counter
    counts = Counter(token for text, _ in training for token in tokenize(text))
    return {"<pad>": 0, "<unk>": 1, **{word: i + 2 for i, (word, _) in enumerate(counts.most_common(max(0, limit - 2)))}}
