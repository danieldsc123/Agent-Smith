from argparse import ArgumentParser
import json
from pathlib import Path
import select
import subprocess
import sys
from tempfile import TemporaryDirectory

from .config import SandboxConfig


def run_repl(worker: subprocess.Popen, timeout: int) -> int:
    assert worker.stdin is not None and worker.stdout is not None
    while True:
        try:
            source = input(">>> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if source.strip() == "exit":
            return 0
        if not source.strip():
            continue
        worker.stdin.write(json.dumps(source) + "\n")
        worker.stdin.flush()
        if not select.select([worker.stdout], [], [], timeout)[0]:
            print("Execution timed out. The sandbox session ended.", file=sys.stderr)
            return 1
        response = worker.stdout.readline()
        if not response:
            print("The sandbox worker exited without a result.", file=sys.stderr)
            return 1
        result = json.loads(response)
        print(result["output"], end="")
        if result["error"]:
            print(result["error"], file=sys.stderr)
        if result["truncated"]:
            print("Sandbox output was truncated.", file=sys.stderr)
        if result["answer"] is not None:
            print(result["answer"])
            return 0


def main() -> int:
    parser = ArgumentParser(description="Open the interactive Agent Smith sandbox.")
    parser.add_argument("config", nargs="?", type=Path)
    transport = parser.add_mutually_exclusive_group()
    transport.add_argument("--mcp-stdio")
    transport.add_argument("--mcp-server")
    args = parser.parse_args()
    if args.mcp_stdio or args.mcp_server:
        parser.error("MCP connections are pending implementation.")

    try:
        config = SandboxConfig()
        if args.config:
            config = SandboxConfig.model_validate_json(args.config.read_text(encoding="utf-8"))
        script = Path(__file__).with_name("worker.py").resolve()
        with TemporaryDirectory(prefix="agent-smith-") as directory:
            with subprocess.Popen(
                [sys.executable, "-I", str(script), str(config.max_memory_mb)],
                cwd=directory,
                env={},
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
                start_new_session=True,
            ) as worker:
                try:
                    return run_repl(worker, config.max_execution_time_seconds)
                finally:
                    if worker.poll() is None:
                        worker.kill()
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError) as exc:
        print(f"Sandbox error: {exc}", file=sys.stderr)
        return 1
