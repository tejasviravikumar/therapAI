CRISIS_TERMS = ("kill myself", "suicide", "end my life", "hurt myself", "self-harm", "harm myself", "don't want to live", "do not want to live")


def detect_crisis(text: str) -> bool:
    normalized = text.casefold()
    return any(term in normalized for term in CRISIS_TERMS)


def crisis_response() -> str:
    return ("I’m really sorry you’re facing this. If you may act on these thoughts or are in immediate danger, "
            "please call your local emergency number now or go to the nearest emergency department. If you can, "
            "reach out to someone you trust and stay with them. In the U.S. or Canada, call or text 988; elsewhere, "
            "find a local crisis line at findahelpline.com. Are you in immediate danger right now?")

