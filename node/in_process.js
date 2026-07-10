'use strict'

// In-process: a session_id set in a trace propagates to the spans that follow it.
// Run: node in_process.js

// Enable LLMObs (agentless) from env before requiring the tracer.
process.env.DD_LLMOBS_ENABLED = process.env.DD_LLMOBS_ENABLED || 'true'
process.env.DD_LLMOBS_ML_APP = process.env.DD_LLMOBS_ML_APP || 'sdk-manual-testing'
process.env.DD_LLMOBS_AGENTLESS_ENABLED = process.env.DD_LLMOBS_AGENTLESS_ENABLED || 'true'

const tracer = require('dd-trace').init()
const llmobs = tracer.llmobs

// No public API returns a span's resolved session, so read it off the internal
// tagger map for local verification (best-effort; falls back to the UI).
let LLMObsTagger
try {
  LLMObsTagger = require('dd-trace/packages/dd-trace/src/llmobs/tagger')
} catch {}
function sessionOf (span) {
  try {
    return LLMObsTagger?.tagMap?.get(span)?.['_ml_obs.session_id']
  } catch {
    return undefined
  }
}

// root has no session; the first child sets one -> it becomes the trace default.
llmobs.trace({ kind: 'workflow', name: 'root' }, () => {
  llmobs.trace({ kind: 'llm', name: 'first', modelName: 'm', sessionId: 'my-session' }, (first) => {
    console.log('first  (sets session):', sessionOf(first))
  })
  llmobs.trace({ kind: 'llm', name: 'second', modelName: 'm' }, (second) => { // no session -> inherits
    console.log('second (inherits)    :', sessionOf(second))
  })
  llmobs.trace({ kind: 'llm', name: 'third', modelName: 'm', sessionId: 'other-session' }, (third) => { // override
    console.log('third  (override)    :', sessionOf(third))
  })
})

llmobs.flush()
console.log('\nFlushed. View sessions in LLM Observability (app: sdk-manual-testing).')
