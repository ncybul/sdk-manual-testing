package main

import (
	"context"
	"fmt"

	"github.com/DataDog/dd-trace-go/v2/llmobs"
)

// inProcess shows Go's in-process session behavior: a session on the root is
// inherited by descendants via the parent chain; an explicit session overrides
// locally. View the session grouping in the LLM Observability UI.
//
// NOTE: unlike dd-trace-py / dd-trace-js, Go does not implement a trace-level
// default, so a sibling under a session-less parent is NOT auto-grouped into the
// trace's session. This PR adds cross-service propagation only.
func inProcess() {
	root, ctx := llmobs.StartWorkflowSpan(context.Background(), "root", llmobs.WithSessionID("my-session"))
	child, cctx := llmobs.StartLLMSpan(ctx, "child", llmobs.WithModelName("m")) // inherits "my-session" via parent chain
	override, _ := llmobs.StartLLMSpan(cctx, "override", llmobs.WithModelName("m"), llmobs.WithSessionID("other-session"))
	override.Finish()
	child.Finish()
	root.Finish()

	fmt.Println("Submitted: root(my-session) -> child(inherits) -> override(other-session).")
	fmt.Println("View session grouping in LLM Observability (app: sdk-manual-testing).")
}
