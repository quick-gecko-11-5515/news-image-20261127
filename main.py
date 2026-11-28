#!/usr/bin/env python3
"""Entrypoint for the news-image-20261127 competition submission.

Copies the pre-rendered deterministic front page (entry.png) into the directory
specified by MAKEFUN_OUTPUT_DIR (defaulting to /output).
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import sys


def main() -> int:
    source_path = Path(__file__).resolve().parent / "entry.png"
    if not source_path.is_file():
        print(f"error: missing rendered image at {source_path}", file=sys.stderr)
        return 1

    output_dir_env = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output").strip()
    output_dir = Path(output_dir_env) if output_dir_env else Path("/output")
    output_dir.mkdir(parents=True, exist_ok=True)

    destination_path = output_dir / "entry.png"
    shutil.copyfile(source_path, destination_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
