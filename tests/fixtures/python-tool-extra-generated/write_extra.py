"""Writes metrics.extra.json, as a regression does with what it measured in the run."""

import json
from pathlib import Path

CONTENT = {"extra": {"source": "generated"}}


def main() -> None:
    Path("metrics.extra.json").write_text(json.dumps(CONTENT) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
