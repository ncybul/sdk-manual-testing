"""In-process: a session_id set in a trace propagates to the spans that follow it.

Run: python in_process.py
"""
import os

from ddtrace.llmobs import LLMObs
from ddtrace.llmobs._utils import get_llmobs_session_id  # internal: the session actually resolved on a span

LLMObs.enable(
    ml_app=os.environ.get("DD_LLMOBS_ML_APP", "sdk-manual-testing"),
    api_key=os.environ["DD_API_KEY"],
    site=os.environ.get("DD_SITE", "datadoghq.com"),
    agentless_enabled=True,
)

# root has no session; the first child sets one -> it becomes the trace default.
with LLMObs.workflow(name="root"):
    with LLMObs.llm(name="first", model_name="m", session_id="my-session") as first:
        pass
    with LLMObs.llm(name="second", model_name="m") as second:  # no session -> inherits the default
        pass
    with LLMObs.llm(name="third", model_name="m", session_id="other-session") as third:  # explicit override
        pass

print("first  (sets session):", get_llmobs_session_id(first))    # my-session
print("second (inherits)    :", get_llmobs_session_id(second))   # my-session
print("third  (override)    :", get_llmobs_session_id(third))    # other-session

LLMObs.flush()
print("\nFlushed. View sessions in LLM Observability (app: sdk-manual-testing).")
