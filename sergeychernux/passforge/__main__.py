"""Точка входа: запуск через ``python -m passforge``."""
import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
