"""In-process session_id behavior: trace default, sibling gap, override, multi-session.

Run: python in_process_session.py
"""
from ddtrace.llmobs import LLMObs

from session_common import enable_llmobs
from session_common import show


def scenario_trace_default_fills_sibling_gap():
    print("\n[1] Trace default fills the sibling gap")
    print("    root has NO session; first child sets one; sibling child should inherit it")
    with LLMObs.workflow(name="root") as root:
        with LLMObs.llm(name="first", model_name="m", session_id="sess-A") as first:
            pass
        with LLMObs.llm(name="second-sibling", model_name="m") as second:
            pass
    show("root (no explicit session)", root)          # -> None currently (parent-adoption gap; see NOTE)
    show("first (explicit)", first)                    # -> sess-A
    show("second-sibling (gap)", second)               # -> sess-A (trace default)


def scenario_override_and_multi_session():
    print("\n[2] Explicit override wins; multi-session coexists")
    print("    root sets sess-X; one child overrides to sess-Y; a gap child gets sess-X")
    with LLMObs.workflow(name="root", session_id="sess-X") as root:
        with LLMObs.llm(name="override", model_name="m", session_id="sess-Y") as override:
            pass
        with LLMObs.llm(name="gap", model_name="m") as gap:
            pass
    show("root (explicit sess-X)", root)               # -> sess-X
    show("override (explicit sess-Y)", override)       # -> sess-Y  (multi-session in one trace)
    show("gap (inherits default)", gap)                # -> sess-X


def main():
    enable_llmobs()
    scenario_trace_default_fills_sibling_gap()
    scenario_override_and_multi_session()
    print("\nFlushing to LLMObs...")
    LLMObs.flush()
    print("Done. Check LLM Observability UI (app: sdk-manual-testing).")
    print(
        "NOTE: a parent that started before any session was set only shows the session in the UI if\n"
        "      the finish-time fallback is present; today the root above may print/report no session\n"
        "      even though its children do. That is the 'parent adopts child session' gap."
    )


if __name__ == "__main__":
    main()
