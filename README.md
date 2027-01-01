# Dragonblood

A fresh workspace for restarting Chat D ND.

See the [living design specification](docs/design/README.md) for architectural
decisions, proposed semantics and worked rulesets. It describes the intended
engine, not a list of features already supported by the native package.

## Native Blood workspace

[`workspace.blood`](workspace.blood) pins [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30).
For macOS 15+ on Apple Silicon, install Xcode Command Line Tools (Apple Clang
17+) and run the following from a clean checkout. This keeps the compiler and
its bundled standard library together outside the repository for this shell.

```sh
archive=blood-0.0.30-macos-arm64.tar.gz
sha256=302e8fa1c7cdf15822870f8c4577eb7fd1f4796f06beedba6f545f2ac55007ed
toolchain=$(mktemp -d) &&
    curl -fsSL "https://github.com/anomalyco/blood/releases/download/v0.0.30/$archive" -o "$toolchain/$archive" &&
    echo "$sha256  $toolchain/$archive" | shasum -a 256 -c - &&
    tar -xzf "$toolchain/$archive" -C "$toolchain" &&
    export PATH="$toolchain:$PATH" &&
    blood --version
```

With `blood 0.0.30` on `PATH`, check the workspace, build a native image and
run the consumer test from the [ruleset package](packages/ruleset):

```sh
blood pkg graph
blood check
blood lint
out=$(mktemp -d)
blood build engine.load --emit dylib -o "$out/engine.dylib"
file "$out/engine.dylib"
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native .)
```

The graph should show `ruleset` → `engine` as a test dependency and `engine`
→ `yaml` as a library dependency, with no engine dependency on `ruleset`.
The `dylib` build checks native code generation (expect a Mach-O arm64 library);
it is not a C API or an input to the test. Blood compiles the test against the
[engine package](packages/engine) directly. Expect `executed=32 passed=32 failed=0`:
14 M1 tests, 10 discovery regressions, and 8 mixed Gatehouse tests. See the
[mixed Gatehouse runbook](packages/ruleset/mixed-gatehouse.md) for the player
trace and controls, and the [ruleset README](packages/ruleset/README.md) for
the original demonstrations.

## Project coordination

- [GitHub Issues](https://github.com/dilling/dragonblood/issues) tracks backlog items and implementation tasks.
- [Dragonblood project](https://github.com/users/dilling/projects/2) organizes deliverables and work status.
- Relevant material from the existing Obsidian notes will be imported selectively.

## Project-management agent

Run `/pm` in OpenCode, or select the `pm` agent, to start or resume project management.
The agent reads the live GitHub backlog and recorded decisions before coordinating work.

- [Working agreement](docs/workflow.md): responsibilities, ticket lifecycle, and completion criteria.
- [Agent harness](docs/harness.md): builder, evaluator, conceptual designer, and DeepSeek worker swarms.
- [Restart context](docs/restart-context.md): background for the first scope conversation.
- [First PM conversation](https://github.com/dilling/dragonblood/issues/1): agree the first restart milestone.

Work is organized as **milestone → deliverable → task**, moving through
**Backlog → Ready → In Progress → Review → Done**.

## Agent commands

| Command | Purpose |
| --- | --- |
| `/pm` | Project coordination and decisions |
| `/design` | Conceptual design with the [configured Designer](docs/harness.md#roles-and-model-routing) and optional [quick or deep read-only research](docs/harness.md#designer-research) |
| `/implement` | Bounded implementation with the [configured Builder](docs/harness.md#roles-and-model-routing) |
| `/swarm` | Builder-coordinated DeepSeek workers; default 4 active / 4 total |
| `/evaluate` | Fresh independent evaluation |

Supply an issue and relevant context with each execution command. Model references
are centralized in `opencode.json`. Large batches are supported as an operating
pattern, not a claim that 50 simultaneous workers have been capacity-tested.
