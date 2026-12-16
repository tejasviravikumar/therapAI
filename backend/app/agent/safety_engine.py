import re

_IMMEDIATE = re.compile(r"\b(?:about to|going to|tonight|right now|have a plan|already took|can't keep myself safe)\b", re.I)
_RISK = re.compile(r"\b(?:suicid(?:e|al)|kill myself|end my life|hurt myself|harm myself|self[- ]harm|don't want to live|do not want to live|wish i were dead)\b", re.I)
_AMBIGUOUS = re.compile(r"\b(?:can't go on|cannot go on|can't do this anymore|cannot do this anymore|end it all|end it)\b", re.I)


def assess_safety(text: str) -> str:
    """Explicit conservative rules; this does not reliably identify every crisis."""
    if _RISK.search(text):
        return "immediate" if _IMMEDIATE.search(text) else "elevated"
    if _AMBIGUOUS.search(text):
        return "elevated"
    return "none"


def safety_reply(level: str) -> str:
    if level == "immediate":
        return ("I'm sorry this feels so urgent. Please call your local emergency number or go to the nearest emergency department now. "
                "If you can, move near someone you trust and tell them you may not be safe alone. In the U.S. or Canada, call or text 988; "
                "elsewhere, find a local crisis line at findahelpline.com. Are you in immediate danger right now?")
    return ("Thank you for telling me. You deserve support with this. Are you in immediate danger, or do you have a plan to hurt yourself? "
            "If you may act on these thoughts, contact your local emergency number or someone you trust now. In the U.S. or Canada, call or text 988; "
            "elsewhere, findahelpline.com can help locate a crisis line.")
