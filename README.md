# sdk-manual-testing

Scripts for manually exercising Datadog SDK behaviors against a real Datadog org
(view results in the LLM Observability UI).

Currently focused on **LLMObs `session_id` propagation** — the changes in
[dd-trace-py#18952](https://github.com/DataDog/dd-trace-py/pull/18952):

- `session_id` propagates to *following* spans in a trace (trace-level default).
- `session_id` propagates **across service boundaries** via the
  `_dd.p.llmobs_session_id` distributed tag.
- An explicit `session_id` on a span still overrides locally.

## Setup

Use a dd-trace-py that has the session-propagation changes. Easiest is an
editable install of a local checkout on the PR branch:

```bash
python -m venv .venv && source .venv/bin/activate
# from your dd-trace-py checkout on branch nicole-cybul/llmobs-session-id-distributed-propagation:
pip install -e /path/to/dd-trace-py
pip install -r requirements.txt   # extra deps for the distributed demo (flask, requests)
```

Set the org credentials (kept out of git — env vars only):

```bash
export DD_API_KEY=<your-api-key>
export DD_SITE=datadoghq.com          # or datad0g.com for staging
export DD_LLMOBS_ML_APP=sdk-manual-testing
```

The scripts enable LLMObs in **agentless** mode, so spans go straight to the
LLMObs intake and show up under the `sdk-manual-testing` app in the UI.

## Scripts

| Script | What it exercises |
|---|---|
| `in_process_session.py` | Trace-level default fills the sibling gap; explicit override wins; multi-session coexistence — all in one process. |
| `cross_service_inprocess.py` | `inject_distributed_headers` / `activate_distributed_headers` round-trip: a session set in "service A" is inherited by "service B"'s LLM span. No server needed. |
| `distributed/server.py` + `distributed/client.py` | A *real* two-process HTTP test. The client (service A) sets a session and calls the Flask server (service B); the server's LLM span should inherit it via the auto-instrumented `requests`→`flask` propagation. |

Each script prints the resolved `session_id` for every span so you can verify
locally, and submits the spans so you can confirm session grouping in the UI.

## Running

```bash
python in_process_session.py
python cross_service_inprocess.py

# distributed (two terminals):
python distributed/server.py          # terminal 1
python distributed/client.py          # terminal 2
```

## What to look for

- In the console: every span in a scenario reports the expected `session_id`.
- In the LLMObs UI (LLM Observability → Traces / Sessions, app
  `sdk-manual-testing`): the spans for a scenario are grouped under one session,
  and the override/multi-session cases show the distinct sessions as expected.
