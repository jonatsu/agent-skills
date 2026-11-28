# The Input Graph

Use this when collapsing duplicate inputs, or when writing Nix code that recurses over a flake's `inputs`.

## Walking the Inputs

Carry a visited set in any Nix code that recurses over `input.inputs`, such as collecting every input's `outPath`.
Inputs can form cycles through `follows`, and an unguarded walk never terminates. Key the set by
`builtins.unsafeDiscardStringContext child.outPath`, because a string with store-path context cannot be an attribute
name. Keep the context-bearing `outPath` in the result, so its consumer still depends on it.

## Duplicate Inputs

Two inputs can be one upstream repository under two names, for example after a rename. A matching `rev` or `narHash`
shows only the same content, which a fork pinned to its parent's commit shares. Confirm with
`gh api repos/<owner>/<name> --jq .full_name`, which follows a rename. Keep the correctly named input, move any
`follows` only the other one carries onto it, then delete the other.

`nix-auto-follow` points nested inputs at a root input of the same name. It does not merge two nested duplicates.
