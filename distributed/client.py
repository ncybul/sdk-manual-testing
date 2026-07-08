"""Service A: sets a session_id, then calls Service B over HTTP.

The auto-instrumented `requests` integration injects the trace context (including
the propagated LLMObs session) onto the outbound `x-datadog-tags` header, so
Service B's LLM span should come back with the same session_id.

Run (with distributed/server.py already running on :8080):
    python distributed/client.py
"""
import os

import ddtrace.auto  # noqa: F401  (auto-instruments requests to inject distributed headers)
from ddtrace.llmobs import LLMObs
import requests


LLMObs.enable(
    ml_app=os.environ.get("DD_LLMOBS_ML_APP", "sdk-manual-testing"),
    api_key=os.environ["DD_API_KEY"],
    site=os.environ.get("DD_SITE", "datadoghq.com"),
    agentless_enabled=True,
)

SESSION = "sess-distributed-A"


def main():
    with LLMObs.workflow(name="service-a-root", session_id=SESSION):
        resp = requests.get("http://localhost:8080/work", timeout=10)
    inherited = resp.json().get("inherited_session_id")
    print(f"[Service A] set session_id={SESSION!r}")
    print(f"[Service B] returned inherited_session_id={inherited!r}")
    print("PASS" if inherited == SESSION else "FAIL — session_id did not propagate")
    LLMObs.flush()


if __name__ == "__main__":
    main()
