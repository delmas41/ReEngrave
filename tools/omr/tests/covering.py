"""`python3 -m tools.omr.tests.covering`: which test files cover a change (ROADMAP 2.771).

The code is `tools/omr/covering.py`. It parses the tree, and `staged.check` counts any file in this folder that
does as a source-text test, which it is not.
"""
import sys

from tools.omr.covering import main

if __name__ == "__main__":
    sys.exit(main())
