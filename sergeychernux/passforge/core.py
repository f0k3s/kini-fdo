"""Ядро генератора паролей «PassForge».

Модуль формирует алфавит, генерирует пароли криптостойким генератором
:mod:`secrets`, рассчитывает энтропию и оценивает стойкость пароля.
"""
from __future__ import annotations

import math
import secrets
import string
from dataclasses import dataclass
from typing import Dict, List

LOWER = string.ascii_lowercase
UPPER = string.ascii_uppercase
DIGITS = string.digits
SPECIAL = "!@#$%^&*()-_=+[]{}:,.?"
SIMILAR = frozenset("lI1O0o")

MIN_LENGTH = 4
MAX_LENGTH = 128
MAX_BATCH = 100
ATTEMPTS_PER_SECOND = 10 ** 10
WEAK_BITS = 50.0
STRONG_BITS = 80.0

MODE_RANDOM = "random"
MODE_MNEMONIC = "mnemonic"
MODE_PIN = "pin"
MODES = (MODE_RANDOM, MODE_MNEMONIC, MODE_PIN)
MODE_TITLES = {
    MODE_RANDOM: "случайный",
    MODE_MNEMONIC: "мнемонический",
    MODE_PIN: "PIN-код",
}

CLASS_ORDER = ("lower", "upper", "digits", "special")
CLASS_SYMBOLS = {
    "lower": LOWER,
    "upper": UPPER,
    "digits": DIGITS,
    "special": SPECIAL,
}
CLASS_TITLES = {
    "lower": "строчные буквы",
    "upper": "прописные буквы",
    "digits": "цифры",
    "special": "специальные символы",
}

VOWELS = "aeiouy"
CONSONANTS = "bcdfghjklmnpqrstvwxz"

COMMON_PASSWORDS = frozenset({
    "password", "123456", "qwerty", "111111", "12345678", "admin",
    "letmein", "1234567890", "qwerty123", "password1", "iloveyou", "abc123",
})


class GeneratorError(ValueError):
    """Ошибка параметров генерации или проверки пароля."""


@dataclass
class Settings:
    """Параметры генерации пароля."""

    length: int = 16
    use_lower: bool = True
    use_upper: bool = True
    use_digits: bool = True
    use_special: bool = False
    exclude_similar: bool = False
    mode: str = MODE_RANDOM

    def validate(self) -> None:
        """Проверить параметры и поднять :class:`GeneratorError` при ошибке."""
        if isinstance(self.length, bool) or not isinstance(self.length, int):
            raise GeneratorError("длина пароля должна быть целым числом")
        if not MIN_LENGTH <= self.length <= MAX_LENGTH:
            raise GeneratorError(
                "длина пароля должна быть от %d до %d" % (MIN_LENGTH, MAX_LENGTH))
        if self.mode not in MODES:
            raise GeneratorError("неизвестный режим генерации: %s" % self.mode)
        if self.mode == MODE_PIN and not self.use_digits:
            raise GeneratorError("режим PIN требует включённых цифр")
        if self.mode == MODE_MNEMONIC and not (self.use_lower or self.use_upper):
            raise GeneratorError("мнемонический режим требует букв")
        if self.mode != MODE_PIN and not enabled_classes(self):
            raise GeneratorError("не выбран ни один класс символов")
        if self.mode == MODE_RANDOM and len(build_alphabet(self)) < 2:
            raise GeneratorError("алфавит содержит менее двух символов")

    def to_dict(self) -> Dict[str, object]:
        """Представить параметры в виде словаря для сохранения в JSON."""
        return {
            "length": self.length,
            "use_lower": self.use_lower,
            "use_upper": self.use_upper,
            "use_digits": self.use_digits,
            "use_special": self.use_special,
            "exclude_similar": self.exclude_similar,
            "mode": self.mode,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "Settings":
        """Восстановить параметры из словаря, полученного из JSON."""
        if not isinstance(data, dict):
            raise GeneratorError("профиль должен быть объектом JSON")
        try:
            settings = cls(
                length=int(data.get("length", 16)),
                use_lower=bool(data.get("use_lower", True)),
                use_upper=bool(data.get("use_upper", True)),
                use_digits=bool(data.get("use_digits", True)),
                use_special=bool(data.get("use_special", False)),
                exclude_similar=bool(data.get("exclude_similar", False)),
                mode=str(data.get("mode", MODE_RANDOM)),
            )
        except (TypeError, ValueError) as exc:
            raise GeneratorError("некорректные параметры профиля: %s" % exc) from exc
        settings.validate()
        return settings


def enabled_classes(settings: Settings) -> List[str]:
    """Вернуть имена включённых классов символов в фиксированном порядке."""
    return [name for name in CLASS_ORDER if getattr(settings, "use_" + name)]


def class_symbols(settings: Settings, name: str) -> str:
    """Вернуть символы класса с учётом исключения похожих символов."""
    text = CLASS_SYMBOLS[name]
    if not settings.exclude_similar:
        return text
    return "".join(ch for ch in text if ch not in SIMILAR)


def build_alphabet(settings: Settings) -> str:
    """Построить алфавит генерации по включённым классам символов."""
    alphabet = "".join(class_symbols(settings, name) for name in enabled_classes(settings))
    if len(alphabet) < 2:
        raise GeneratorError("алфавит содержит менее двух символов")
    return alphabet


def _pick(alphabet: str) -> str:
    """Выбрать один символ алфавита криптостойким способом."""
    return alphabet[secrets.randbelow(len(alphabet))]


def _shuffle(items: List[str]) -> None:
    """Перемешать список алгоритмом Фишера — Йетса на базе ``secrets``."""
    for index in range(len(items) - 1, 0, -1):
        swap = secrets.randbelow(index + 1)
        items[index], items[swap] = items[swap], items[index]


def _generate_random(settings: Settings) -> str:
    """Сгенерировать случайный пароль с гарантией всех классов символов."""
    alphabet = build_alphabet(settings)
    required = [class_symbols(settings, name) for name in enabled_classes(settings)]
    if settings.length < len(required):
        raise GeneratorError("длина пароля меньше числа включённых классов")
    chars = [_pick(group) for group in required]
    while len(chars) < settings.length:
        chars.append(_pick(alphabet))
    _shuffle(chars)
    return "".join(chars)


def _generate_pin(settings: Settings) -> str:
    """Сгенерировать PIN-код из цифр заданной длины."""
    return "".join(_pick(DIGITS) for _ in range(settings.length))


def _generate_mnemonic(settings: Settings) -> str:
    """Сгенерировать запоминающийся пароль из слогов «согласная + гласная»."""
    blocks: List[str] = []
    while settings.length - 2 * len(blocks) >= 2:
        blocks.append(_pick(CONSONANTS) + _pick(VOWELS))
    tail = ""
    if settings.length - 2 * len(blocks):
        tail = _pick(DIGITS)
    password = "".join(blocks) + tail
    if settings.use_upper:
        password = password.capitalize()
    if settings.use_special:
        password = password[:-1] + _pick(SPECIAL)
    return password


def generate_password(settings: Settings) -> str:
    """Сгенерировать пароль по заданным параметрам."""
    settings.validate()
    if settings.mode == MODE_PIN:
        return _generate_pin(settings)
    if settings.mode == MODE_MNEMONIC:
        return _generate_mnemonic(settings)
    return _generate_random(settings)


def generate_batch(settings: Settings, count: int) -> List[str]:
    """Сгенерировать пакет уникальных паролей."""
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= MAX_BATCH:
        raise GeneratorError("количество паролей должно быть от 1 до %d" % MAX_BATCH)
    settings.validate()
    passwords: List[str] = []
    seen = set()
    attempts = 0
    limit = count * 20
    while len(passwords) < count and attempts < limit:
        attempts += 1
        candidate = generate_password(settings)
        if candidate in seen:
            continue
        seen.add(candidate)
        passwords.append(candidate)
    if len(passwords) < count:
        raise GeneratorError("не удалось получить нужное число уникальных паролей")
    return passwords


def alphabet_size(settings: Settings) -> int:
    """Оценить мощность алфавита, из которого выбирается пароль."""
    if settings.mode == MODE_PIN:
        return len(DIGITS)
    if settings.mode == MODE_MNEMONIC:
        size = len(set(CONSONANTS + VOWELS))
        size += len(DIGITS) if settings.use_digits else 0
        size += len(SPECIAL) if settings.use_special else 0
        return size
    return len(build_alphabet(settings))


def entropy_bits(length: int, size: int) -> float:
    """Вычислить энтропию пароля по формуле H = L * log2(N)."""
    if length <= 0 or size < 2:
        return 0.0
    return length * math.log2(size)


def strength(bits: float) -> str:
    """Классифицировать стойкость пароля по величине энтропии."""
    if bits < WEAK_BITS:
        return "низкая"
    if bits < STRONG_BITS:
        return "средняя"
    return "высокая"


def crack_seconds(bits: float, attempts_per_second: float = ATTEMPTS_PER_SECOND) -> float:
    """Оценить среднее время перебора пароля в секундах."""
    if attempts_per_second <= 0:
        return 0.0
    try:
        total = 2.0 ** bits
    except OverflowError:
        total = float("inf")
    return total / 2.0 / attempts_per_second


def human_duration(seconds: float) -> str:
    """Представить длительность в удобных единицах измерения."""
    if seconds <= 0:
        return "мгновенно"
    if seconds < 60:
        return "менее минуты"
    if seconds < 3600:
        return "%.1f мин" % (seconds / 60.0)
    if seconds < 86400:
        return "%.1f ч" % (seconds / 3600.0)
    if seconds < 3.156e7:
        return "%.1f сут" % (seconds / 86400.0)
    return _human_years(seconds / 3.156e7)


def _human_years(years: float) -> str:
    """Записать длительность в годах с подходящей размерностью."""
    if years < 1000:
        return "%.0f лет" % years
    if years < 1e6:
        return "%.1f тыс. лет" % (years / 1e3)
    if years < 1e9:
        return "%.1f млн лет" % (years / 1e6)
    return "%.1f млрд лет" % (years / 1e9)


def _password_warnings(password: str, present: List[str]) -> List[str]:
    """Собрать предупреждения о слабых местах проверяемого пароля."""
    warnings: List[str] = []
    if len(password) < 8:
        warnings.append("длина меньше 8 символов")
    if len(present) < 2:
        warnings.append("используется менее двух классов символов")
    if len(set(password)) < len(password):
        warnings.append("есть повторяющиеся символы")
    if any(ch in SIMILAR for ch in password):
        warnings.append("содержит легко перепутываемые символы (l, I, 1, O, 0)")
    if password.lower() in COMMON_PASSWORDS:
        warnings.append("пароль входит в список часто используемых")
    return warnings


def analyze_password(password: str) -> Dict[str, object]:
    """Проверить произвольный пароль и вернуть его характеристики."""
    if not password:
        raise GeneratorError("пароль не может быть пустым")
    present = [name for name in CLASS_ORDER
               if any(ch in CLASS_SYMBOLS[name] for ch in password)]
    size = sum(len(CLASS_SYMBOLS[name]) for name in present)
    bits = entropy_bits(len(password), size)
    return {
        "length": len(password),
        "classes": present,
        "alphabet": size,
        "entropy": bits,
        "strength": strength(bits),
        "crack": human_duration(crack_seconds(bits)),
        "warnings": _password_warnings(password, present),
    }


def describe(settings: Settings) -> List[str]:
    """Описать текущие параметры генерации в виде строк для интерфейса."""
    lines = [
        "Длина ............. %d симв." % settings.length,
        "Классы ............ %s" % (", ".join(
            CLASS_TITLES[name] for name in enabled_classes(settings)) or "нет"),
        "Похожие символы ... %s" % ("исключены" if settings.exclude_similar else "разрешены"),
        "Режим ............. %s" % MODE_TITLES.get(settings.mode, settings.mode),
        "Алфавит ........... %d симв." % alphabet_size(settings),
    ]
    bits = entropy_bits(settings.length, alphabet_size(settings))
    lines.append("Энтропия .......... %.1f бит" % bits)
    lines.append("Стойкость ......... %s" % strength(bits))
    return lines
