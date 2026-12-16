import argparse
import json
import random
from pathlib import Path
import sys

import numpy as np
import torch
from sklearn.metrics import f1_score, accuracy_score, classification_report, confusion_matrix
from torch.utils.data import DataLoader, Dataset

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(Path(__file__).parent))
from app.ml.model import EmotionClassifier
from app.ml.preprocessing import tokenize
from dataset_loader import LABELS, build_vocabulary, read_split


class TextDataset(Dataset):
    def __init__(self, rows, vocab, max_length): self.rows, self.vocab, self.max_length = rows, vocab, max_length
    def __len__(self): return len(self.rows)
    def __getitem__(self, index):
        text, label = self.rows[index]
        ids = [self.vocab.get(t, 1) for t in tokenize(text)[:self.max_length]] or [1]
        ids += [0] * (self.max_length - len(ids))
        return torch.tensor(ids), LABELS.index(label)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path(__file__).parent / "dataset")
    parser.add_argument("--config", type=Path, default=Path(__file__).parent / "config/default.json")
    parser.add_argument("--artifacts", type=Path, default=Path(__file__).parent / "artifacts/emotion")
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    random.seed(cfg["seed"]); np.random.seed(cfg["seed"]); torch.manual_seed(cfg["seed"])
    torch.use_deterministic_algorithms(True, warn_only=True)
    if hasattr(torch.backends, "cudnn"):
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(cfg["seed"])
    # Each original split remains separate; only training data constructs vocabulary/weights.
    train_rows = read_split(args.data_dir / "train.txt")
    val_rows = read_split(args.data_dir / "val.txt")
    test_rows = read_split(args.data_dir / "test.txt")
    vocab = build_vocabulary(train_rows, cfg["vocab_limit"])
    cfg["vocab_size"] = len(vocab); cfg["num_classes"] = len(LABELS); cfg["pad_id"] = 0
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    loader = lambda rows, shuffle: DataLoader(TextDataset(rows, vocab, cfg["max_length"]), batch_size=cfg["batch_size"], shuffle=shuffle)
    train_loader, val_loader, test_loader = loader(train_rows, True), loader(val_rows, False), loader(test_rows, False)
    model_cfg = {key: cfg[key] for key in ("vocab_size", "embedding_dim", "hidden_dim", "layers", "dropout", "num_classes", "pad_id")}
    model = EmotionClassifier(**model_cfg).to(device)
    labels = np.array([LABELS.index(label) for _, label in train_rows])
    counts = np.bincount(labels, minlength=len(LABELS))
    weights = np.divide(labels.size, len(LABELS) * counts, out=np.zeros(len(LABELS), dtype=float), where=counts > 0) if cfg["class_weighting"] else np.ones(len(LABELS))
    loss_fn = torch.nn.CrossEntropyLoss(weight=torch.tensor(weights, dtype=torch.float32, device=device))
    optimizer = torch.optim.AdamW(model.parameters(), lr=cfg["learning_rate"], weight_decay=cfg["weight_decay"])
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="max", factor=0.5, patience=1)
    best, stale, best_state = -1.0, 0, None
    for epoch in range(cfg["epochs"]):
        model.train()
        for x, y in train_loader:
            x, y = x.to(device), y.to(device); optimizer.zero_grad(set_to_none=True)
            loss = loss_fn(model(x), y); loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), cfg["gradient_clip"]); optimizer.step()
        model.eval(); actual, predicted = [], []
        with torch.inference_mode():
            for x, y in val_loader:
                pred = model(x.to(device)).argmax(1).cpu().tolist(); predicted.extend(pred); actual.extend(y.tolist())
        score = f1_score(actual, predicted, average="macro", zero_division=0); scheduler.step(score)
        print(f"epoch={epoch + 1} validation_macro_f1={score:.4f}")
        if score > best:
            best, stale, best_state = score, 0, {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        else:
            stale += 1
            if stale >= cfg["patience"]: break
    model.load_state_dict(best_state); model.eval(); actual, predicted = [], []
    with torch.inference_mode():
        for x, y in test_loader:
            predicted.extend(model(x.to(device)).argmax(1).cpu().tolist()); actual.extend(y.tolist())
    args.artifacts.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), args.artifacts / "model.pt")
    (args.artifacts / "vocabulary.json").write_text(json.dumps(vocab, ensure_ascii=False), encoding="utf-8")
    metadata = {"format_version": 1, "model_version": "v1", "labels": LABELS, "model_config": {**model_cfg, "max_length": cfg["max_length"]}, "training_config": cfg, "preprocessing": {"tokenizer": "unicode-regex-casefold-v1", "max_length": cfg["max_length"]}}
    (args.artifacts / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    report = {"accuracy": accuracy_score(actual, predicted), "macro_f1": f1_score(actual, predicted, average="macro", zero_division=0), "weighted_f1": f1_score(actual, predicted, average="weighted", zero_division=0), "classification_report": classification_report(actual, predicted, labels=range(len(LABELS)), target_names=LABELS, output_dict=True, zero_division=0), "confusion_matrix": confusion_matrix(actual, predicted, labels=range(len(LABELS))).tolist()}
    (args.artifacts / "evaluation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"test_accuracy={report['accuracy']:.4f} test_macro_f1={report['macro_f1']:.4f}")


if __name__ == "__main__": main()
