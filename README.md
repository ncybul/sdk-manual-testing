# sdk-manual-testing

Minimal scripts for manually testing LLMObs `session_id` propagation across the
Datadog tracing SDKs. Each language lives in its own directory.

The behavior under test (per the session-propagation PRs):
- A `session_id` set in a trace propagates to the spans that follow it (the first
  session becomes the trace-level default; later spans, including those under a
  session-less parent, inherit it).
- It propagates across service boundaries via the `_dd.p.llmobs_sid` tag.
- An explicit `session_id` on a span still overrides locally.

| Language | Directory | PR |
|---|---|---|
| Python | [`python/`](./python) | [dd-trace-py#18952](https://github.com/DataDog/dd-trace-py/pull/18952) |
| Node.js | [`node/`](./node) | [dd-trace-js#9279](https://github.com/DataDog/dd-trace-js/pull/9279) |

Common env for both (spans go to LLM Observability under the `sdk-manual-testing` app):

```bash
export DD_API_KEY=<your-api-key>
export DD_SITE=datadoghq.com          # or datad0g.com for staging
export DD_LLMOBS_ML_APP=sdk-manual-testing
```

Each directory has two scripts:
- `in_process.*` — trace-default fill + explicit override, in one process.
- `cross_service.*` — a `session_id` set in service A is inherited by service B.

Each prints the resolved `session_id` per span (and/or the propagated value) and
flushes to LLMObs so you can confirm session grouping in the UI.

## Python (`python/`)

Install a dd-trace-py with the changes (editable install of a local checkout on
the PR branch), then run:

```bash
pip install -e /path/to/dd-trace-py
python python/in_process.py
python python/cross_service.py
```

## Node.js (`node/`)

Install a dd-trace-js with the changes, then run. The cross-service script uses a
real HTTP call, so keep APM tracing enabled (the default); LLMObs still ships
agentless, so a local Agent isn't required (you may see harmless Agent-connection
warnings).

```bash
cd node
npm install /path/to/dd-trace-js      # or: npm install DataDog/dd-trace-js#<branch>
node in_process.js
node cross_service.js
```
