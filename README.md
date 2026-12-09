*This project has been created as part of the 42 curriculum by danda-si, ja-alves.*

# Agent Smith

## Description

Agent Smith is a code agent for two benchmarks. MBPP tasks produce Python
function code. SWE-bench tasks produce a Git patch for a repository in a
benchmark container. The project is at the scaffold stage.

## Instructions

Install Python 3.10 and uv, then run `uv sync` at the repository root.

```sh
uv run python -m agent_mbpp --help
uv run python -m agent_swebench --help
uv run sandbox --help
```

The benchmark entry points expose their argument interfaces. On Linux, run
`uv run sandbox` to try the restricted REPL. Enter `x = 2`, then
`print(x + 3)`, and enter `exit` or send EOF to close. Pass
`sandbox_template.json` to load worker limits from a file. Provider
credentials will come from the environment.

## System architecture

| Path | Responsibility |
| --- | --- |
| `agent_smith/core/` | Shared output models and task budgets. The agent loop and response extraction belong here. |
| `agent_smith/sandbox/` | Configuration and CLI. The isolated worker and MCP client belong here. |
| `agent_smith/providers/` | Provider adapters, usage tracking, and credential rotation. |
| `agent_smith/benchmarks/` | Input models and shared CLI arguments. Task setup and result collection belong here. |
| `sandbox_template.json` | Sample import and directory allowlists, timeout, and memory settings. |
| `config/models.json` | Placeholder for the provider and model catalog. |

## Agent loop

The orchestrator will request a model response, extract executable Python,
send it to the sandbox, and append the real observation to the conversation.
Both benchmarks share the output schema and use separate task budgets. The
sandbox will signal completion through its built-in `final_answer`.

## Sandbox design

The REPL uses a separate Linux worker with a persistent namespace, a restricted
Python syntax subset, a memory limit, an execution timeout, and bounded output.
A timeout ends the session and discards its state. The initial worker supports
basic expressions and allowlisted builtins. Configurable imports and directory
access, MCP discovery and transports, and evaluator integration are pending.

## Tool implementation

The root-level MCP server entry points `mcp_tools_mbpp.py` and
`mcp_tools_swebench.py` will be added with the tools. MBPP will run the given
assertions on candidate code. SWE-bench will expose file, search, test, command,
and patch tools scoped to the task repository. Both MCP servers are intended to
work independently of the agent loop.

## Benchmark results and analysis

Benchmark runs are pending. `BENCHMARK_REPORT.md` will summarize the model
comparison and link to the corresponding evaluation evidence.

## Resources

- The 42 Agent Smith subject, version 1.1.
- Python 3.10, uv, Pydantic, and Model Context Protocol documentation.
- Codex helped summarize the subject and draft this initial scaffold, including
  the JSON contracts, command-line interfaces, and README.
