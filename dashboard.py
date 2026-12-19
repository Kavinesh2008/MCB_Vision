"""Compatibility entry point for the unified MCB-VISION Streamlit app."""

import runpy
from pathlib import Path


runpy.run_path(str(Path(__file__).resolve().with_name("app.py")), run_name="__main__")
