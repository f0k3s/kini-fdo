"""PassForge — консольный генератор паролей заданной сложности."""
from .core import (
    GeneratorError,
    Settings,
    alphabet_size,
    analyze_password,
    entropy_bits,
    generate_batch,
    generate_password,
    strength,
)

__version__ = "1.0"
__all__ = [
    "GeneratorError",
    "Settings",
    "alphabet_size",
    "analyze_password",
    "entropy_bits",
    "generate_batch",
    "generate_password",
    "strength",
]
