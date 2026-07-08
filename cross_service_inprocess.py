"""Cross-service session propagation without a server, via inject/activate headers.

Simulates two services in one process:
  - Service A: a workflow with a session_id, injects distributed headers.
  - Service B: activates those headers, creates an LLM span that should inherit the session.

Run: python cross_service_inprocess.py
"""
from ddtrace import tracer
from ddtrace.llmobs import LLMObs

from session_common import enable_llmobs
from session_common import show


def main():
    enable_llmobs()

    print("\n[Service A] workflow with session 'sess-from-A' -> inject headers")
    with LLMObs.workflow(name="service-a-root", session_id="sess-from-A") as a_root:
        with tracer.trace("outbound-call") as a_child:
            headers = LLMObs.inject_distributed_headers({}, span=a_child)
    show("service-a-root", a_root)
    print(f"  injected header present: {'_dd.p.llmobs_session_id' in headers.get('x-datadog-tags', '')}")

    print("\n[Service B] activate headers -> LLM span should inherit 'sess-from-A'")
    LLMObs.activate_distributed_headers(headers)
    with LLMObs.llm(name="service-b-llm", model_name="m") as b_span:
        pass
    show("service-b-llm (inherited)", b_span)           # -> sess-from-A

    print("\n[Service B] explicit override still wins")
    LLMObs.activate_distributed_headers(headers)
    with LLMObs.llm(name="service-b-override", model_name="m", session_id="sess-local-B") as b_override:
        pass
    show("service-b-override", b_override)              # -> sess-local-B

    print("\nFlushing to LLMObs...")
    LLMObs.flush()
    print("Done. Check LLM Observability UI (app: sdk-manual-testing).")


if __name__ == "__main__":
    main()
