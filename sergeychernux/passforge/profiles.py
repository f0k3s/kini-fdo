"""Хранение профилей настроек «PassForge» в формате JSON."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, Optional

from .core import (
    MODE_MNEMONIC,
    MODE_PIN,
    GeneratorError,
    Settings,
)

PROFILE_VERSION = 1
DEFAULT_PROFILES = {
    "Сбалансированный": Settings(length=16),
    "Максимальный": Settings(length=24, use_special=True),
    "PIN": Settings(length=6, use_lower=False, use_upper=False, use_special=False,
                    mode=MODE_PIN),
    "Мнемонический": Settings(length=16, use_special=False, mode=MODE_MNEMONIC),
}


def default_profiles() -> Dict[str, Settings]:
    """Вернуть копию встроенных профилей."""
    return {name: Settings(**vars(value)) for name, value in DEFAULT_PROFILES.items()}


def profiles_path() -> Path:
    """Определить путь к файлу профилей пользователя."""
    base = os.environ.get("PASSFORGE_HOME")
    root = Path(base) if base else Path.home() / ".passforge"
    return root / "profiles.json"


def _read_json(target: Path) -> Dict[str, object]:
    """Прочитать JSON-файл, превратив ошибки ввода-вывода в понятное сообщение."""
    try:
        text = target.read_text(encoding="utf-8")
    except OSError as exc:
        raise GeneratorError("не удалось прочитать файл профилей: %s" % exc) from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise GeneratorError("файл профилей повреждён: %s" % exc) from exc
    if not isinstance(data, dict):
        raise GeneratorError("неверная структура файла профилей")
    return data


def load_profiles(path: Optional[Path] = None) -> Dict[str, Settings]:
    """Загрузить профили из файла; если файла нет — вернуть встроенные."""
    target = Path(path) if path else profiles_path()
    if not target.exists():
        return default_profiles()
    data = _read_json(target)
    raw = data.get("profiles")
    if not isinstance(raw, dict):
        raise GeneratorError("неверная структура файла профилей: нет раздела profiles")
    profiles: Dict[str, Settings] = {}
    for name, value in raw.items():
        profiles[str(name)] = Settings.from_dict(value)
    return profiles or default_profiles()


def write_profiles(profiles: Dict[str, Settings], path: Optional[Path] = None) -> Path:
    """Атомарно записать профили в файл и вернуть путь."""
    target = Path(path) if path else profiles_path()
    payload = {
        "version": PROFILE_VERSION,
        "profiles": {name: settings.to_dict() for name, settings in profiles.items()},
    }
    temporary = target.with_suffix(".tmp")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2),
                             encoding="utf-8")
        os.replace(temporary, target)
    except OSError as exc:
        raise GeneratorError("не удалось сохранить профили: %s" % exc) from exc
    return target


def save_profile(name: str, settings: Settings, path: Optional[Path] = None) -> Path:
    """Сохранить профиль под указанным именем."""
    clean = (name or "").strip()
    if not clean:
        raise GeneratorError("имя профиля не может быть пустым")
    settings.validate()
    profiles = load_profiles(path)
    profiles[clean] = settings
    return write_profiles(profiles, path)


def delete_profile(name: str, path: Optional[Path] = None) -> bool:
    """Удалить профиль; вернуть признак успешного удаления."""
    profiles = load_profiles(path)
    if name not in profiles:
        return False
    del profiles[name]
    write_profiles(profiles, path)
    return True


def get_profile(name: str, path: Optional[Path] = None) -> Settings:
    """Получить профиль по имени или поднять ошибку."""
    profiles = load_profiles(path)
    if name not in profiles:
        raise GeneratorError("профиль «%s» не найден" % name)
    return profiles[name]
