#!/usr/bin/env python3
"""Run the writing skill's cleanse command from its historical checkout path."""

import runpy
import sys
from pathlib import Path


if __name__ == "__main__":
    scripts = Path(__file__).resolve().parents[2] / "skills" / "human-writing" / "scripts"
    sys.path.insert(0, str(scripts))
    runpy.run_path(str(scripts / "cleanse.py"), run_name="__main__")
