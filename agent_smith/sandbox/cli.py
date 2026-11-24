from argparse import ArgumentParser
from pathlib import Path


def main() -> int:
    parser = ArgumentParser(description="Open the interactive Agent Smith sandbox.")
    parser.add_argument("config", nargs="?", type=Path)
    transport = parser.add_mutually_exclusive_group()
    transport.add_argument("--mcp-stdio")
    transport.add_argument("--mcp-server")
    parser.parse_args()
    parser.exit(1, "Sandbox execution is pending implementation.\n")
