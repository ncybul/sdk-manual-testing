'use strict'

// Cross-service: a session_id set in service A propagates to service B's spans.
// Uses a real HTTP call between two in-process "services"; the auto-instrumented
// http client/server carries the session on the x-datadog-tags header (no manual
// inject/extract API in the Node SDK).
// Run: node cross_service.js

process.env.DD_LLMOBS_ENABLED = process.env.DD_LLMOBS_ENABLED || 'true'
process.env.DD_LLMOBS_ML_APP = process.env.DD_LLMOBS_ML_APP || 'sdk-manual-testing'
process.env.DD_LLMOBS_AGENTLESS_ENABLED = process.env.DD_LLMOBS_AGENTLESS_ENABLED || 'true'

const tracer = require('dd-trace').init()
const llmobs = tracer.llmobs
const http = require('http')

// Service B: its LLM span should inherit the caller's session. The propagated
// session rides the x-datadog-tags header, which we also echo back to verify.
const server = http.createServer((req, res) => {
  llmobs.trace({ kind: 'llm', name: 'service-b', modelName: 'm' }, () => {
    const tags = req.headers['x-datadog-tags'] || ''
    const entry = tags.split(',').find((t) => t.startsWith('_dd.p.llmobs_sid='))
    const inherited = entry ? entry.split('=')[1] : null
    res.setHeader('content-type', 'application/json')
    res.end(JSON.stringify({ inherited_session_id: inherited }))
  })
})

server.listen(8080, () => {
  // Service A: set a session, then call service B while it is active.
  llmobs.trace({ kind: 'workflow', name: 'service-a', sessionId: 'my-session' }, () => {
    http.get('http://localhost:8080/work', (res) => {
      let body = ''
      res.on('data', (d) => { body += d })
      res.on('end', () => {
        const inherited = JSON.parse(body).inherited_session_id
        console.log('service-b inherited session:', inherited)
        console.log(inherited === 'my-session' ? 'PASS' : 'FAIL - session did not propagate')
        llmobs.flush()
        server.close()
      })
    })
  })
})
