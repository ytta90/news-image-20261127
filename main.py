"""main.py — entrypoint for the news-image-20261127 entry (Python 3.13).

Regenerates the day's image deterministically into the output directory
(MAKEFUN_OUTPUT_DIR, or /output in the grader) by running render.py.
Run it twice and the bytes are identical.

Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from render import render

OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

if __name__ == "__main__":
    render(os.path.join(OUT, "entry.png"))
    print("wrote", os.path.join(OUT, "entry.png"))
