// Manual test for LLMObs session_id propagation (dd-trace-go).
//
//	go run . cross-service   # session set in service A propagates to service B
//	go run . in-process      # session on the root is inherited by descendants
package main

import (
	"fmt"
	"os"

	"github.com/DataDog/dd-trace-go/v2/ddtrace/tracer"
)

func main() {
	agentless := os.Getenv("DD_LLMOBS_AGENTLESS_ENABLED") != "false" // default true; set to false to run without an API key
	if err := tracer.Start(
		tracer.WithLLMObsEnabled(true),
		tracer.WithLLMObsMLApp(getenv("DD_LLMOBS_ML_APP", "sdk-manual-testing")),
		tracer.WithLLMObsAgentlessEnabled(agentless),
	); err != nil {
		fmt.Println("tracer.Start error:", err)
		os.Exit(1)
	}
	defer tracer.Stop()

	scenario := "cross-service"
	if len(os.Args) > 1 {
		scenario = os.Args[1]
	}
	switch scenario {
	case "cross-service":
		crossService()
	case "in-process":
		inProcess()
	default:
		fmt.Println("usage: go run . [cross-service|in-process]")
	}
}

func getenv(key, def string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return def
}
