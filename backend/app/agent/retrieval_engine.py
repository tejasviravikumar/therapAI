import json
from pathlib import Path

_CONTENT = json.loads((Path(__file__).with_name("content.json")).read_text(encoding="utf-8"))


def retrieve(text: str) -> dict | None:
    normalized = text.casefold()
    matches = [(sum(normalized.count(word) for word in item["keywords"]), item) for item in _CONTENT]
    score, item = max(matches, key=lambda pair: pair[0], default=(0, None))
    return item if score else None
