# Conversational agent

`agent/orchestrator.py` processes each request in this order: assess safety; run local emotion inference only for non-risk messages and when an artifact exists; retrieve short-lived context; choose dialogue state; retrieve matching reviewed content; generate a deterministic response; append bounded context. The emotion classifier never decides safety.

Safety rules live in `safety_engine.py`, independently of the six-class model. Explicit self-harm language routes to supportive questions and human/emergency resource encouragement; immediate-intent indicators raise the urgency. These conservative rules can miss risk and are not a crisis assessment. Rules are not returned through the API.

The finite state machine includes GREETING, EXPLORATION, EMOTIONAL_SUPPORT, COPING_SUPPORT, CLOSING, and SAFETY_SUPPORT. Safety has priority; ordinary transitions use message intent and previous state, not emotion labels alone. `context_manager.py` retains only a bounded number of turns per user-scoped session, expires inactivity after a configurable period, and supports deletion. Volatile context does not survive restarts or synchronize across workers.

Reviewed response material is maintained in `agent/content.json`, separated from response code. Retrieval uses deterministic keyword matches; the response engine selects a state-appropriate follow-up or retrieved support. It makes no diagnosis and uses no external LLM or paid API.
