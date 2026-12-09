"""Persistent worker for the initial, restricted REPL."""

import ast
import contextlib
import json
import resource
import sys


BUILTINS = {
    function.__name__: function
    for function in (abs, all, any, bool, dict, enumerate, float, int, len, list,
                     max, min, print, range, reversed, set, sorted, str, sum, tuple, zip)
}

ALLOWED_NODES = (
    ast.Module, ast.Assign, ast.Expr, ast.Name, ast.Load, ast.Store,
    ast.Constant, ast.List, ast.Tuple, ast.Set, ast.Dict,
    ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare, ast.Subscript, ast.Slice,
    ast.Call, ast.operator, ast.unaryop, ast.boolop, ast.cmpop,
)


class Output:
    limit = 8192

    def __init__(self):
        self.value = ""
        self.truncated = False

    def write(self, value):
        remaining = self.limit - len(self.value)
        self.value += value[:remaining]
        self.truncated |= len(value) > remaining
        return len(value)

    def flush(self):
        pass


class Finished(Exception):
    pass


def final_answer(answer):
    if not isinstance(answer, str):
        raise TypeError("final_answer expects a string")
    raise Finished(answer)


def compile_entry(source):
    tree = ast.parse(source, mode="exec")
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED_NODES):
            raise ValueError(f"Unsupported syntax: {type(node).__name__}")
        if isinstance(node, ast.Name) and (
            node.id.startswith("_") or
            isinstance(node.ctx, ast.Store) and node.id in BUILTINS
        ):
            raise ValueError(f"Reserved name: {node.id}")
        if isinstance(node, ast.Call) and (
            not isinstance(node.func, ast.Name) or node.func.id not in BUILTINS
        ):
            raise ValueError("Only sandbox builtins may be called")
    return compile(tree, "<sandbox>", "exec")


def main():
    memory = int(sys.argv[1]) * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    BUILTINS["final_answer"] = final_answer
    namespace = {"__builtins__": BUILTINS}
    for line in sys.stdin:
        output = Output()
        error = None
        answer = None
        try:
            compiled = compile_entry(json.loads(line))
            with contextlib.redirect_stdout(output):
                exec(compiled, namespace)
        except Finished as exc:
            answer = str(exc)[:Output.limit]
            output.truncated |= len(str(exc)) > Output.limit
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"[:Output.limit]
        print(json.dumps({
            "output": output.value,
            "truncated": output.truncated,
            "error": error,
            "answer": answer,
        }), flush=True)


if __name__ == "__main__":
    main()
