# sdk-manual-testing

Minimal scripts for manually testing LLMObs `session_id` propagation
([dd-trace-py#18952](https://github.com/DataDog/dd-trace-py/pull/18952)).

## Setup

Install a dd-trace-py that has the session-propagation changes (editable install
of a local checkout on the PR branch is easiest):

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e /path/to/dd-trace-py
export DD_API_KEY=<your-api-key>
export DD_SITE=datadoghq.com          # or datad0g.com for staging
export DD_LLMOBS_ML_APP=sdk-manual-testing
```

Scripts run in agentless mode, so spans show up under the `sdk-manual-testing`
app in LLM Observability.

## Scripts

| Script | Scenario |
|---|---|
| `in_process.py` | A `session_id` set in a trace propagates to the following spans (incl. a sibling under a session-less parent); an explicit `session_id` still overrides. |
| `cross_service.py` | A `session_id` set in service A propagates across a distributed boundary to service B's spans. |

```bash
python in_process.py
python cross_service.py
```

Each prints the resolved `session_id` per span (via the internal
`get_llmobs_session_id` helper) and flushes to LLMObs so you can confirm session
grouping in the UI.
