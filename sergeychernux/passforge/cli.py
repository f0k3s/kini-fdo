"""Консольный интерфейс генератора паролей «PassForge»."""
from __future__ import annotations

import csv
import getpass
import sys
from pathlib import Path
from typing import Dict, List, Optional

from . import profiles as store
from .core import (
    ATTEMPTS_PER_SECOND,
    CLASS_ORDER,
    CLASS_TITLES,
    MAX_BATCH,
    MAX_LENGTH,
    MIN_LENGTH,
    MODE_MNEMONIC,
    MODE_PIN,
    MODE_RANDOM,
    MODE_TITLES,
    STRONG_BITS,
    WEAK_BITS,
    GeneratorError,
    Settings,
    alphabet_size,
    analyze_password,
    crack_seconds,
    entropy_bits,
    generate_batch,
    generate_password,
    human_duration,
    strength,
)

WIDTH = 62
VERSION = "1.0"


def _rule(char: str = "-") -> None:
    """Напечатать горизонтальную линию."""
    print("  " + char * WIDTH)


def _title(text: str) -> None:
    """Напечатать заголовок экрана."""
    _rule("=")
    print("  " + text.center(WIDTH))
    _rule("=")


def _ask(prompt: str, default: str = "") -> str:
    """Запросить строку; пустой ввод означает значение по умолчанию."""
    suffix = " [%s]" % default if default else ""
    try:
        raw = input("  %s%s: " % (prompt, suffix))
    except EOFError:
        raise GeneratorError("ввод прерван")
    raw = raw.strip()
    return raw or default


def _ask_int(prompt: str, default: int, low: int, high: int) -> int:
    """Запросить целое число с проверкой диапазона и повтором ввода."""
    while True:
        raw = _ask("%s (от %d до %d)" % (prompt, low, high), str(default))
        try:
            value = int(raw)
        except ValueError:
            print("  Ошибка: нужно целое число, например %d." % default)
            continue
        if low <= value <= high:
            return value
        print("  Ошибка: допустимый диапазон — от %d до %d." % (low, high))


def _ask_bool(prompt: str, default: bool) -> bool:
    """Запросить ответ «да/нет»."""
    hint = "да" if default else "нет"
    while True:
        raw = _ask(prompt + " (да/нет)", hint).lower()
        if raw in ("да", "д", "yes", "y", "1"):
            return True
        if raw in ("нет", "н", "no", "n", "0"):
            return False
        print("  Ошибка: ответьте «да» или «нет».")


def _menu(state: Dict[str, object]) -> None:
    """Нарисовать главное меню с текущими параметрами."""
    settings = state["settings"]
    _title('ГЕНЕРАТОР ПАРОЛЕЙ "PassForge" версия %s' % VERSION)
    print("  Профиль: %-18s Длина: %-3d Режим: %s"
          % (state["profile"], settings.length, MODE_TITLES.get(settings.mode, settings.mode)))
    _rule()
    items = [
        ("1", "Сгенерировать пароль"),
        ("2", "Настроить параметры генерации"),
        ("3", "Сгенерировать пакет паролей"),
        ("4", "Проверить стойкость своего пароля"),
        ("5", "Сохранить результаты в файл"),
        ("6", "Профили настроек"),
        ("7", "Справка"),
        ("0", "Выход"),
    ]
    for key, text in items:
        print("   %s. %s" % (key, text))
    _rule()


def _show_result(password: str, settings: Settings) -> None:
    """Показать пароль и его характеристики."""
    size = alphabet_size(settings)
    bits = entropy_bits(len(password), size)
    _rule("=")
    print("   Пароль ............ %s" % password)
    print("   Длина ............. %d симв." % len(password))
    print("   Алфавит ........... %d симв." % size)
    print("   Энтропия .......... %.1f бит" % bits)
    print("   Стойкость ......... %s" % strength(bits).upper())
    print("   Время перебора .... %s (%.0e попыток/с)"
          % (human_duration(crack_seconds(bits)), ATTEMPTS_PER_SECOND))
    _rule("=")


def cmd_generate(state: Dict[str, object]) -> None:
    """Обработать пункт меню «Сгенерировать пароль»."""
    password = generate_password(state["settings"])
    state["results"] = [password]
    _show_result(password, state["settings"])


def cmd_batch(state: Dict[str, object]) -> None:
    """Обработать пункт меню «Сгенерировать пакет паролей»."""
    count = _ask_int("Количество паролей", 10, 1, MAX_BATCH)
    passwords = generate_batch(state["settings"], count)
    state["results"] = passwords
    for index, password in enumerate(passwords, start=1):
        print("  %3d. %s" % (index, password))
    settings = state["settings"]
    bits = entropy_bits(settings.length, alphabet_size(settings))
    print("  Сгенерировано %d паролей, энтропия каждого %.1f бит."
          % (len(passwords), bits))


def _edit_length(settings: Settings) -> None:
    """Изменить длину пароля."""
    settings.length = _ask_int("Новая длина пароля", settings.length, MIN_LENGTH, MAX_LENGTH)
    print("  Длина изменена: %d" % settings.length)


def _edit_mode(settings: Settings) -> None:
    """Изменить режим генерации."""
    modes = [MODE_RANDOM, MODE_MNEMONIC, MODE_PIN]
    print("   1. случайный   2. мнемонический   3. PIN-код")
    number = _ask_int("Новый режим", 1, 1, len(modes))
    settings.mode = modes[number - 1]
    if settings.mode == MODE_PIN:
        settings.use_digits = True
    print("  Режим изменён: %s" % MODE_TITLES.get(settings.mode, settings.mode))


def _apply_setting_choice(settings: Settings, choice: str) -> None:
    """Применить изменение одного параметра по номеру пункта меню."""
    if choice == "1":
        _edit_length(settings)
    elif choice in ("2", "3", "4", "5"):
        name = CLASS_ORDER[int(choice) - 2]
        value = not getattr(settings, "use_" + name)
        setattr(settings, "use_" + name, value)
        print("  Класс «%s»: %s" % (CLASS_TITLES[name], "включён" if value else "выключен"))
    elif choice == "6":
        settings.exclude_similar = not settings.exclude_similar
        print("  Исключение похожих: %s"
              % ("включено" if settings.exclude_similar else "выключено"))
    elif choice == "7":
        _edit_mode(settings)
    else:
        print("  Ошибка: нет такого пункта.")


def cmd_settings(state: Dict[str, object]) -> None:
    """Обработать пункт меню «Настроить параметры генерации»."""
    settings = state["settings"]
    while True:
        print("  НАСТРОЙКИ ГЕНЕРАЦИИ")
        _rule()
        _print_settings(settings)
        _rule()
        choice = _ask("Изменить пункт (Enter — сохранить, 0 — отмена)", "")
        if choice == "0":
            return
        if not choice:
            settings.validate()
            state["profile"] = "пользовательский"
            print("  Параметры сохранены.")
            return
        _apply_setting_choice(settings, choice)


def _print_settings(settings: Settings) -> None:
    """Напечатать таблицу текущих параметров генерации."""
    labels = ["Длина пароля"]
    labels += [CLASS_TITLES[name].capitalize() for name in CLASS_ORDER]
    labels += ["Исключать похожие (l, I, 1, O, 0)", "Режим генерации"]
    values = ["%d" % settings.length]
    values += ["включено" if getattr(settings, "use_" + name) else "выключено"
               for name in CLASS_ORDER]
    values += ["включено" if settings.exclude_similar else "выключено",
               MODE_TITLES.get(settings.mode, settings.mode)]
    for number, (label, value) in enumerate(zip(labels, values), start=1):
        print("   %d. %s %s" % (number, (label + " ").ljust(34, "."), value))


def cmd_check(state: Dict[str, object]) -> None:
    """Обработать пункт меню «Проверить стойкость своего пароля»."""
    print("  Ввод пароля не отображается на экране.")
    try:
        password = getpass.getpass("  Пароль: ")
    except (EOFError, KeyboardInterrupt):
        print("\n  Проверка отменена.")
        return
    result = analyze_password(password)
    _rule()
    print("   Длина ............. %d" % result["length"])
    print("   Классы ............ %s"
          % ", ".join(CLASS_TITLES[name] for name in result["classes"]))
    print("   Энтропия .......... %.1f бит" % result["entropy"])
    print("   Стойкость ......... %s" % str(result["strength"]).upper())
    print("   Время перебора .... %s" % result["crack"])
    warnings = result["warnings"]
    if warnings:
        print("   Замечания:")
        for note in warnings:
            print("     - %s" % note)
    else:
        print("   Замечаний нет.")
    _rule()


def _write_txt(target: Path, passwords: List[str]) -> None:
    """Записать пароли в текстовый файл."""
    lines = ["# PassForge: файл содержит пароли в открытом виде", ""]
    lines.extend(passwords)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_csv(target: Path, passwords: List[str]) -> None:
    """Записать пароли в CSV-файл."""
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter=";")
        writer.writerow(["N", "password"])
        for index, password in enumerate(passwords, start=1):
            writer.writerow([index, password])


def cmd_export(state: Dict[str, object]) -> None:
    """Обработать пункт меню «Сохранить результаты в файл»."""
    passwords = state.get("results") or []
    if not passwords:
        print("  Сначала сгенерируйте хотя бы один пароль.")
        return
    print("  ВНИМАНИЕ: файл будет содержать пароли в открытом виде.")
    if not _ask_bool("Продолжить", False):
        print("  Сохранение отменено.")
        return
    target = Path(_ask("Имя файла (.txt или .csv)", "passwords.txt"))
    if target.exists() and not _ask_bool("Файл существует, перезаписать", False):
        print("  Сохранение отменено.")
        return
    try:
        if target.suffix.lower() == ".csv":
            _write_csv(target, passwords)
        else:
            _write_txt(target, passwords)
    except OSError as exc:
        print("  Ошибка записи файла: %s" % exc)
        return
    print("  Сохранено %d паролей в файл %s" % (len(passwords), target))


def cmd_profiles(state: Dict[str, object]) -> None:
    """Обработать пункт меню «Профили настроек»."""
    profiles = store.load_profiles()
    print("  Доступные профили:")
    for name, settings in profiles.items():
        print("   - %-18s длина %-3d режим %s"
              % (name, settings.length, MODE_TITLES.get(settings.mode, settings.mode)))
    print("   1 - загрузить   2 - сохранить текущие настройки   3 - удалить   0 - назад")
    choice = _ask("Действие", "0")
    if choice == "1":
        name = _ask("Имя профиля", "Сбалансированный")
        state["settings"] = store.get_profile(name)
        state["profile"] = name
        print("  Профиль «%s» загружен." % name)
    elif choice == "2":
        name = _ask("Имя нового профиля", "Мой профиль")
        store.save_profile(name, state["settings"])
        print("  Профиль «%s» сохранён в %s" % (name, store.profiles_path()))
    elif choice == "3":
        name = _ask("Имя профиля", "")
        if name and store.delete_profile(name):
            print("  Профиль «%s» удалён." % name)
        else:
            print("  Профиль не найден.")


def cmd_help(state: Optional[Dict[str, object]] = None) -> None:
    """Показать справку по программе."""
    _title("СПРАВКА")
    print("  Программа генерирует пароли на основе модуля secrets —")
    print("  криптостойкого генератора псевдослучайных чисел.")
    print("  Энтропия считается как H = L * log2(N), где L — длина,")
    print("  N — мощность алфавита. Чем больше H, тем дольше перебор.")
    print("  Стойкость: низкая — до %.0f бит, средняя — до %.0f бит," % (WEAK_BITS, STRONG_BITS))
    print("  высокая — свыше %.0f бит." % STRONG_BITS)
    print("  Ограничения: длина %d..%d, пакет 1..%d паролей."
          % (MIN_LENGTH, MAX_LENGTH, MAX_BATCH))
    print("  Пароли не передаются по сети и не записываются в журналы.")
    _rule()


HANDLERS = {
    "1": cmd_generate,
    "2": cmd_settings,
    "3": cmd_batch,
    "4": cmd_check,
    "5": cmd_export,
    "6": cmd_profiles,
    "7": cmd_help,
}


def main(argv: Optional[List[str]] = None) -> int:
    """Запустить интерактивный цикл программы."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    state = {"settings": Settings(), "profile": "Сбалансированный", "results": []}
    while True:
        _menu(state)
        try:
            choice = _ask("Выберите пункт меню", "1")
        except GeneratorError:
            print("\n  Завершение работы.")
            return 0
        if choice in ("0", "q", "выход"):
            print("  До свидания.")
            return 0
        handler = HANDLERS.get(choice)
        if handler is None:
            print("  Ошибка: нет такого пункта меню.")
            continue
        try:
            handler(state)
        except GeneratorError as exc:
            print("  Ошибка: %s" % exc)
        except KeyboardInterrupt:
            print("\n  Действие отменено.")
