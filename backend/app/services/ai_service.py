from collections.abc import AsyncIterator
from app.agent.orchestrator import process_message
from app.agent.memory import memory


class ProviderUnavailable(RuntimeError):
    """Retained compatibility exception for existing API handlers."""


def set_predictor(predictor):
    global _predictor
    _predictor = predictor


_predictor = None


async def respond(session_id: str, text: str) -> tuple[str, bool]:
    from starlette.concurrency import run_in_threadpool
    result = await run_in_threadpool(process_message, session_id, text, _predictor)
    memory.append(session_id, "user", text)
    memory.append(session_id, "assistant", result["reply"])
    return result["reply"], result["crisis_detected"]


async def stream_response(session_id: str, text: str) -> AsyncIterator[str]:
    reply, _ = await respond(session_id, text)
    yield reply
