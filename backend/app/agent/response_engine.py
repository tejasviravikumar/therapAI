from app.agent.dialogue_manager import DialogueState


def generate(text: str, state: DialogueState, context: list[dict], retrieved: dict | None, emotion: dict | None) -> str:
    if emotion and emotion.get("user_correction"):
        return "Thanks for correcting me. I don't want to put a feeling on you. How would you describe it?"
    if state == DialogueState.CLOSING:
        return "Thanks for sharing this with me. Take care, and you can return whenever you'd like."
    if state == DialogueState.GREETING:
        return "Hi, I'm here to listen. What's been on your mind?"
    if emotion and emotion.get("uncertain"):
        return "I may not be reading this right, and I don't want to assume. What has this been feeling like for you?"
    if retrieved:
        return f"{retrieved['support']}"
    if state == DialogueState.COPING_SUPPORT:
        return "We can think through one manageable next step together. What feels most possible in this moment?"
    if context and context[-1].get("topic"):
        return "You mentioned " + context[-1]["topic"].replace("_", " ") + ". What part of that feels most important to talk through now?"
    return "That sounds like a lot to carry. Would you like to tell me what happened, or what kind of support would feel helpful right now?"
