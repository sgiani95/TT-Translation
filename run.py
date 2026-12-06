#!/usr/bin/env python3
"""
Direct entry point for TT-Translation.

Run with:
    python3 run.py
or press the Play button on this file in VS Code.
"""

import sys
from pathlib import Path

# Ensure the package directory is on the path when run directly
sys.path.insert(0, str(Path(__file__).parent))

from tt_translation.app_tkinter import main

if __name__ == "__main__":
    main()
