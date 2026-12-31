"""Usage: python cli.py file.py"""
import sys

from codeguard.report import check_file

if len(sys.argv) != 2:
    sys.exit(__doc__)
check_file(sys.argv[1])
