"""Cross-service: a session_id set in service A propagates to service B's spans.

Simulates two services in one process via the distributed-headers API.
Run: python cross_service.py
"""
import os

from ddtrace import tracer
from ddtrace.llmobs import LLMObs
from ddtrace.llmobs._utils import get_llmobs_session_id  # internal: the session actually resolved on a span

LLMObs.enable(
    ml_app=os.environ.get("DD_LLMOBS_ML_APP", "sdk-manual-testing"),
    api_key=os.environ["DD_API_KEY"],
    site=os.environ.get("DD_SITE", "datadoghq.com"),
    agentless_enabled=True,
)

# Service A: set a session, then inject distributed headers on an outbound call.
with LLMObs.workflow(name="service-a", session_id="my-session"):
    with tracer.trace("outbound-call") as outbound:
        headers = LLMObs.inject_distributed_headers({}, span=outbound)

# Service B: continue the trace from those headers; its LLM span inherits the session.
LLMObs.activate_distributed_headers(headers)
with LLMObs.llm(name="service-b", model_name="m") as service_b:
    pass

print("service-b inherited session:", get_llmobs_session_id(service_b))  # my-session

LLMObs.flush()
print("\nFlushed. View sessions in LLM Observability (app: sdk-manual-testing).")
