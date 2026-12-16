import json
from pathlib import Path
import torch

from app.ml.model import EmotionClassifier
from app.ml.preprocessing import tokenize

LABELS = ["joy", "sadness", "anger", "fear", "love", "surprise"]


class EmotionPredictor:
    def __init__(self, artifact_dir: str, uncertainty_threshold: float = 0.42):
        self.artifact_dir = Path(artifact_dir)
        self.threshold = uncertainty_threshold
        self.model = None
        self.vocabulary = None
        self.config = None
        self.version = None
        self.device = torch.device("cpu")

    @property
    def available(self) -> bool:
        return self.model is not None

    def load(self) -> bool:
        files = [self.artifact_dir / name for name in ("model.pt", "vocabulary.json", "metadata.json")]
        if not all(path.is_file() for path in files):
            return False
        metadata = json.loads(files[2].read_text(encoding="utf-8"))
        if metadata.get("labels") != LABELS or metadata.get("format_version") != 1:
            raise ValueError("Emotion model artifacts have an unsupported format or label mapping")
        config = metadata["model_config"]
        preprocessing = metadata.get("preprocessing", {})
        if (preprocessing.get("tokenizer") != "unicode-regex-casefold-v1"
                or preprocessing.get("max_length") != config.get("max_length")
                or not isinstance(config.get("max_length"), int) or config["max_length"] < 1
                or not metadata.get("model_version")):
            raise ValueError("Emotion model preprocessing metadata is incompatible")
        model_config = {key: value for key, value in config.items() if key != "max_length"}
        vocabulary = json.loads(files[1].read_text(encoding="utf-8"))
        if len(vocabulary) != model_config["vocab_size"] or vocabulary.get("<pad>") != 0 or vocabulary.get("<unk>") != 1:
            raise ValueError("Emotion model vocabulary is incompatible with model metadata")
        if set(vocabulary.values()) != set(range(len(vocabulary))):
            raise ValueError("Emotion model vocabulary IDs must be contiguous")
        model = EmotionClassifier(**model_config)
        state = torch.load(files[0], map_location=self.device, weights_only=True)
        model.load_state_dict(state, strict=True)
        model.eval()
        self.model, self.vocabulary, self.config = model, vocabulary, config
        self.version = metadata["model_version"]
        return True

    def predict(self, text: str) -> dict:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("message must contain non-whitespace text")
        if self.model is None:
            raise RuntimeError("Emotion model artifacts are not installed")
        tokens = tokenize(text)[: self.config["max_length"]]
        ids = [self.vocabulary.get(token, 1) for token in tokens] or [1]
        ids += [0] * (self.config["max_length"] - len(ids))
        with torch.inference_mode():
            probabilities = torch.softmax(self.model(torch.tensor([ids], dtype=torch.long)), dim=-1)[0].tolist()
        index = max(range(len(probabilities)), key=probabilities.__getitem__)
        confidence = float(probabilities[index])
        return {"emotion": LABELS[index] if confidence >= self.threshold else None,
                "confidence": confidence, "probabilities": dict(zip(LABELS, map(float, probabilities))),
                "model_version": self.version, "uncertain": confidence < self.threshold}
