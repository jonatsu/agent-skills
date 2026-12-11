# Getting Started with the Tern Go SDK

## Install

```sh
go get github.com/tern-example/tern-go@latest
```

## Write your first program

Create `main.go`:

```go
package main

import (
	"context"
	"fmt"

	tern "github.com/tern-example/tern-go"
)

func main() {
	client := tern.NewClient()
	jobs, _ := client.Jobs.List(context.Background())
	fmt.Println(len(jobs), "jobs")
}
```

## Run it

```sh
go run .
```

You should see the number of jobs in your workspace.
