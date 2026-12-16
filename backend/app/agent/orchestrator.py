from app.agent.context_manager import context
from app.agent.dialogue_manager import next_state
from app.agent.retrieval_engine import retrieve
from app.agent.response_engine import generate
from app.agent.safety_engine import assess_safety, safety_reply


def process_message(session_key: str, message: str, predictor=None) -> dict:
    safety = assess_safety(message)
    prediction = None
    # Safety decision precedes emotion classification; never allow model confidence to gate it.
    if safety == "none" and predictor is not None and predictor.available:
        try:
            prediction = predictor.predict(message)
        except ValueError:
            prediction = None
    history = context.get(session_key)
    correction = any(term in message.casefold() for term in ("that's not how i feel", "that is not how i feel", "you got that wrong", "i don't feel", "i do not feel"))
    if correction:
        prediction = {**(prediction or {}), "user_correction": message[:240]}
    state = next_state(message, history[-1].get("state") if history else None, safety)
    matched = retrieve(message) if safety == "none" else None
    reply = safety_reply(safety) if safety != "none" else generate(message, state, history, matched, prediction)
    context.append(session_key, {"state": state.value, "topic": matched["topic"] if matched else None,
                                 "prediction": prediction, "user_correction": message[:240] if correction else None,
                                 "user_message": message[:1000]})
    return {"reply": reply, "crisis_detected": safety != "none", "safety_level": safety,
            "emotion": prediction, "dialogue_state": state.value}
