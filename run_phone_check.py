#!/usr/bin/env python3
"""Run the checker: python3 run_phone_check.py check|bulk|plan"""

import sys

from phonecheck.cli import main

if __name__ == "__main__":
    sys.exit(main())
