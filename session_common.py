"""Shared helpers for the session_id manual-test scripts."""
import os
import sys

from ddtrace.llmobs import LLMObs

# Internal helper — fine for a manual test script; it returns the session_id
# actually resolved onto a span (own, inherited, or trace-default).
from ddtrace.llmobs._utils import get_llmobs_session_id


def enable_llmobs():
    """Enable LLMObs in agentless mode from env vars (DD_API_KEY, DD_SITE, DD_LLMOBS_ML_APP)."""
    if not os.environ.get("DD_API_KEY"):
        sys.exit("Set DD_API_KEY (and optionally DD_SITE, DD_LLMOBS_ML_APP) first. See README.")
    LLMObs.enable(
        ml_app=os.environ.get("DD_LLMOBS_ML_APP", "sdk-manual-testing"),
        api_key=os.environ["DD_API_KEY"],
        site=os.environ.get("DD_SITE", "datadoghq.com"),
        agentless_enabled=True,
    )


def show(label, span):
    """Print the session_id resolved onto a span."""
    print(f"  {label:<28} session_id={get_llmobs_session_id(span)!r}")
