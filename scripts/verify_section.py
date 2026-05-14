#!/usr/bin/env python3
"""
Thin CLI wrapper for marker-level verification.
The reusable implementation should live in:
    eb_benchmark.marker_verification
"""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from eb_benchmark.marker_verification import main


if __name__ == "__main__":
    main()
