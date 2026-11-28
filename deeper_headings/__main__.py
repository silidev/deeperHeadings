"""Entry point for `python -m deeper_headings`."""

import sys

from deeper_headings.cli import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
