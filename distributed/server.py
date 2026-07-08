"""Service B: a Flask server whose LLM span should inherit the caller's session_id.

The session is carried on the real `x-datadog-tags` header by the auto-instrumented
requests -> flask propagation (no manual inject/activate needed).

Run: python distributed/server.py   (listens on :8080)
"""
import os

# ddtrace.auto patches flask so the incoming distributed context (including the
# propagated LLMObs session) is extracted automatically.
import ddtrace.auto  # noqa: F401  (import for side effect)
from ddtrace.llmobs import LLMObs
from ddtrace.llmobs._utils import get_llmobs_session_id
from flask import Flask


LLMObs.enable(
    ml_app=os.environ.get("DD_LLMOBS_ML_APP", "sdk-manual-testing"),
    api_key=os.environ["DD_API_KEY"],
    site=os.environ.get("DD_SITE", "datadoghq.com"),
    agentless_enabled=True,
)

app = Flask(__name__)


@app.route("/work")
def work():
    # This LLM span is a distributed child of the client's span; it should inherit
    # the session_id the client set, with no explicit session passed here.
    with LLMObs.llm(name="service-b-llm", model_name="m") as span:
        session_id = get_llmobs_session_id(span)
    print(f"[Service B] service-b-llm inherited session_id={session_id!r}")
    LLMObs.flush()
    return {"inherited_session_id": session_id}


if __name__ == "__main__":
    app.run(port=8080)
