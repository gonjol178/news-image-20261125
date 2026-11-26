"""Entry point for the make.fun news-image-20261125 entry.

Renders "The Dawn Gazette" (Wednesday 25 November 2026) to
$MAKEFUN_OUTPUT_DIR/entry.png via compose.py. Standard library only,
no network, deterministic.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import compose


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if len(sys.argv) > 1:
        out_dir = sys.argv[1]
    if not out_dir:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out_dir, exist_ok=True)
    data = compose.build_page(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
