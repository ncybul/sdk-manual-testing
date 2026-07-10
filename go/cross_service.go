package main

import (
	"context"
	"fmt"
	"net/http"
	"strings"

	"github.com/DataDog/dd-trace-go/v2/ddtrace/tracer"
	"github.com/DataDog/dd-trace-go/v2/llmobs"
)

// crossService sets a session in "service A", injects distributed headers, and
// verifies the session rides the x-datadog-tags header (the _dd.p.llmobs_sid tag).
// It then continues the trace as "service B" and starts an LLM span that should
// inherit the session (view the grouping in the LLM Observability UI).
func crossService() {
	// Service A: session on the workflow, then an outbound (APM) span whose headers we inject.
	wf, ctx := llmobs.StartWorkflowSpan(context.Background(), "service-a", llmobs.WithSessionID("my-session"))
	clientSpan, _ := tracer.StartSpanFromContext(ctx, "http.client.request")
	headers := http.Header{}
	if err := tracer.Inject(clientSpan.Context(), tracer.HTTPHeadersCarrier(headers)); err != nil {
		fmt.Println("inject error:", err)
	}
	clientSpan.Finish()

	inherited := propagatedSession(headers)
	fmt.Println("propagated session on x-datadog-tags:", inherited)
	if inherited == "my-session" {
		fmt.Println("PASS")
	} else {
		fmt.Println("FAIL - session did not propagate")
	}

	// Service B: continue the trace from the headers; its LLM span inherits the session.
	if spanCtx, err := tracer.Extract(tracer.HTTPHeadersCarrier(headers)); err == nil {
		serverSpan, sctx := tracer.StartSpanFromContext(context.Background(), "http.server.request", tracer.ChildOf(spanCtx))
		bSpan, _ := llmobs.StartLLMSpan(sctx, "service-b", llmobs.WithModelName("m"))
		bSpan.Finish()
		serverSpan.Finish()
	}
	wf.Finish()

	fmt.Println("Flushed. View sessions in LLM Observability (app: sdk-manual-testing).")
}

// propagatedSession returns the session_id carried on the x-datadog-tags header.
func propagatedSession(h http.Header) string {
	for _, kv := range strings.Split(h.Get("x-datadog-tags"), ",") {
		if strings.HasPrefix(kv, "_dd.p.llmobs_sid=") {
			return strings.TrimPrefix(kv, "_dd.p.llmobs_sid=")
		}
	}
	return ""
}
