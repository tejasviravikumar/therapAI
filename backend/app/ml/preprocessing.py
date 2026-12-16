import re
import unicodedata

TOKEN_PATTERN = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)?|[^\w\s]", re.UNICODE)


def tokenize(text: str) -> list[str]:
    normalized = unicodedata.normalize("NFKC", text).casefold().strip()
    return TOKEN_PATTERN.findall(normalized)
