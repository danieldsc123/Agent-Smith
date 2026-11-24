"""Shared command-line arguments for the benchmark entry points."""

from argparse import ArgumentParser
from pathlib import Path


def benchmark_main(benchmark: str) -> int:
    parser = ArgumentParser(description=f"Run the {benchmark} benchmark agent.")
    parser.add_argument("--task-file", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--model-name", required=True)
    parser.add_argument("--provider-url", required=True)
    parser.parse_args()
    parser.exit(1, f"The {benchmark} runner is pending implementation.\n")
