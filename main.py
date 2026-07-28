"""CLI entry for SOD agent."""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from agent import DEFAULT_PROMPT, run_scan


def main() -> None:
    load_dotenv()
    print(asyncio.run(run_scan(DEFAULT_PROMPT)))


if __name__ == "__main__":
    main()
