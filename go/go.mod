module sdk-manual-testing

go 1.25.0

require github.com/DataDog/dd-trace-go/v2 v2.9.0

// The session-propagation change isn't in a released version yet. Point this at
// your local dd-trace-go checkout on the PR branch, then tidy:
//   go mod edit -replace github.com/DataDog/dd-trace-go/v2=/path/to/dd-trace-go
//   go mod tidy
