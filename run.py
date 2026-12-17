"""Starts turkce-sifre-analizi from the root: adds src/ to the path and opens the web interface.

Usage:
    python run.py      ->  http://127.0.0.1:5000
"""
import os
import runpy
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
sys.path.insert(0, SRC)
runpy.run_path(os.path.join(SRC, "web.py"), run_name="__main__")
