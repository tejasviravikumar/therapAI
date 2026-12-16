from enum import Enum


class DialogueState(str, Enum):
    GREETING = "GREETING"
    EXPLORATION = "EXPLORATION"
    EMOTIONAL_SUPPORT = "EMOTIONAL_SUPPORT"
    COPING_SUPPORT = "COPING_SUPPORT"
    CLOSING = "CLOSING"
    SAFETY_SUPPORT = "SAFETY_SUPPORT"


def next_state(text: str, previous: str | None, safety: str) -> DialogueState:
    if safety != "none": return DialogueState.SAFETY_SUPPORT
    t = text.casefold().strip()
    if any(x in t for x in ("bye", "goodbye", "that's all", "that is all")): return DialogueState.CLOSING
    if previous is None and any(t == x or t.startswith(x + " ") for x in ("hi", "hello", "hey")): return DialogueState.GREETING
    if any(x in t for x in ("what should i do", "help me cope", "how can i", "exercise")): return DialogueState.COPING_SUPPORT
    if any(x in t for x in ("feel", "feeling", "sad", "happy", "angry", "scared", "love")): return DialogueState.EMOTIONAL_SUPPORT
    if previous is None: return DialogueState.EXPLORATION
    return DialogueState.EXPLORATION
