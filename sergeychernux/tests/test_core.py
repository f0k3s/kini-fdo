"""Модульные тесты ядра генератора паролей."""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from passforge.core import (  # noqa: E402
    DIGITS,
    MAX_BATCH,
    SPECIAL,
    GeneratorError,
    Settings,
    alphabet_size,
    analyze_password,
    build_alphabet,
    class_symbols,
    crack_seconds,
    enabled_classes,
    entropy_bits,
    generate_batch,
    generate_password,
    human_duration,
    strength,
)


class TestAlphabet(unittest.TestCase):
    """Проверка построения алфавита генерации."""

    def test_all_classes_give_84_symbols(self):
        settings = Settings(use_special=True)
        self.assertEqual(len(build_alphabet(settings)), 84)

    def test_default_settings_give_62_symbols(self):
        self.assertEqual(len(build_alphabet(Settings())), 62)

    def test_exclude_similar_removes_six_symbols(self):
        settings = Settings(use_special=True, exclude_similar=True)
        alphabet = build_alphabet(settings)
        self.assertEqual(len(alphabet), 78)
        for symbol in 'lI1O0o':
            self.assertNotIn(symbol, alphabet)

    def test_single_class_alphabet(self):
        settings = Settings(use_lower=False, use_upper=False, use_special=False)
        self.assertEqual(build_alphabet(settings), DIGITS)

    def test_enabled_classes_order_is_stable(self):
        self.assertEqual(enabled_classes(Settings(use_special=True)),
                         ['lower', 'upper', 'digits', 'special'])

    def test_class_symbols_respects_exclusion(self):
        self.assertNotIn('l', class_symbols(Settings(exclude_similar=True), 'lower'))

    def test_empty_alphabet_raises_error(self):
        settings = Settings(use_lower=False, use_upper=False,
                            use_digits=False, use_special=False)
        with self.assertRaises(GeneratorError):
            build_alphabet(settings)


class TestGeneration(unittest.TestCase):
    """Проверка генерации паролей."""

    def test_length_is_exact(self):
        for length in (4, 8, 16, 32, 64, 128):
            with self.subTest(length=length):
                password = generate_password(Settings(length=length, use_special=True))
                self.assertEqual(len(password), length)

    def test_every_class_is_present(self):
        settings = Settings(length=16, use_special=True)
        for _ in range(100):
            password = generate_password(settings)
            self.assertTrue(any(ch.islower() for ch in password))
            self.assertTrue(any(ch.isupper() for ch in password))
            self.assertTrue(any(ch.isdigit() for ch in password))
            self.assertTrue(any(ch in SPECIAL for ch in password))

    def test_disabled_class_is_absent(self):
        settings = Settings(length=30, use_digits=False, use_special=False)
        for _ in range(50):
            password = generate_password(settings)
            self.assertFalse(any(ch.isdigit() for ch in password))

    def test_excluded_symbols_do_not_occur(self):
        settings = Settings(length=40, use_special=False, exclude_similar=True)
        for _ in range(30):
            password = generate_password(settings)
            for symbol in 'lI1O0o':
                self.assertNotIn(symbol, password)

    def test_passwords_differ_between_calls(self):
        settings = Settings(length=16, use_special=True)
        generated = {generate_password(settings) for _ in range(200)}
        self.assertGreater(len(generated), 195)

    def test_pin_mode_contains_only_digits(self):
        password = generate_password(Settings(length=6, mode='pin'))
        self.assertEqual(len(password), 6)
        self.assertTrue(password.isdigit())

    def test_mnemonic_mode_has_exact_length(self):
        for length in (8, 16, 20):
            with self.subTest(length=length):
                password = generate_password(Settings(length=length, mode='mnemonic'))
                self.assertEqual(len(password), length)

    def test_batch_is_unique(self):
        passwords = generate_batch(Settings(length=12, use_special=True), MAX_BATCH)
        self.assertEqual(len(passwords), MAX_BATCH)
        self.assertEqual(len(set(passwords)), MAX_BATCH)

    def test_batch_rejects_wrong_count(self):
        for count in (0, -1, MAX_BATCH + 1):
            with self.subTest(count=count):
                with self.assertRaises(GeneratorError):
                    generate_batch(Settings(), count)


class TestEntropy(unittest.TestCase):
    """Проверка расчёта энтропии и оценки стойкости."""

    def test_known_value_62_alphabet(self):
        self.assertAlmostEqual(entropy_bits(16, 62), 16 * math.log2(62), places=6)

    def test_known_value_70_alphabet(self):
        self.assertAlmostEqual(entropy_bits(16, 70), 98.1, delta=0.1)

    def test_known_value_20_chars(self):
        self.assertAlmostEqual(entropy_bits(20, 62), 119.1, delta=0.1)

    def test_degenerate_values(self):
        self.assertEqual(entropy_bits(0, 62), 0.0)
        self.assertEqual(entropy_bits(16, 1), 0.0)

    def test_strength_thresholds(self):
        self.assertEqual(strength(49.9), 'низкая')
        self.assertEqual(strength(50.0), 'средняя')
        self.assertEqual(strength(79.9), 'средняя')
        self.assertEqual(strength(80.0), 'высокая')

    def test_alphabet_size_for_modes(self):
        self.assertEqual(alphabet_size(Settings(mode='pin')), 10)
        self.assertEqual(alphabet_size(Settings()), 62)
        self.assertEqual(alphabet_size(Settings(use_special=True)), 84)

    def test_crack_time_grows_with_entropy(self):
        self.assertLess(crack_seconds(40), crack_seconds(80))

    def test_human_duration_units(self):
        self.assertEqual(human_duration(0), 'мгновенно')
        self.assertIn('мин', human_duration(120))
        self.assertIn('ч', human_duration(7200))
        self.assertIn('лет', human_duration(3.156e8))


class TestAnalysis(unittest.TestCase):
    """Проверка анализа пользовательского пароля."""

    def test_weak_password_has_warnings(self):
        result = analyze_password('123456')
        self.assertEqual(result['strength'], 'низкая')
        self.assertTrue(result['warnings'])

    def test_common_password_is_detected(self):
        result = analyze_password('qwerty')
        self.assertTrue(any('часто используемых' in note for note in result['warnings']))

    def test_strong_password_has_no_warnings(self):
        result = analyze_password('Xq7Lm2Rt9Kp4')
        self.assertEqual(result['strength'], 'средняя')
        self.assertEqual(result['warnings'], [])

    def test_classes_are_detected(self):
        result = analyze_password('aB3!')
        self.assertEqual(result['classes'], ['lower', 'upper', 'digits', 'special'])
        self.assertEqual(result['alphabet'], 84)

    def test_empty_password_raises_error(self):
        with self.assertRaises(GeneratorError):
            analyze_password('')

    def test_repeated_symbols_are_reported(self):
        result = analyze_password('aaaaAAAA1111')
        self.assertTrue(any('повторяющиеся' in note for note in result['warnings']))


class TestSettings(unittest.TestCase):
    """Проверка валидации и сериализации параметров."""

    def test_short_length_rejected(self):
        with self.assertRaises(GeneratorError):
            Settings(length=3).validate()

    def test_long_length_rejected(self):
        with self.assertRaises(GeneratorError):
            Settings(length=129).validate()

    def test_unknown_mode_rejected(self):
        with self.assertRaises(GeneratorError):
            Settings(mode='magic').validate()

    def test_pin_without_digits_rejected(self):
        with self.assertRaises(GeneratorError):
            Settings(mode='pin', use_digits=False).validate()

    def test_settings_roundtrip(self):
        original = Settings(length=24, use_special=True, exclude_similar=True,
                            mode='mnemonic')
        restored = Settings.from_dict(original.to_dict())
        self.assertEqual(original, restored)

    def test_broken_profile_rejected(self):
        with self.assertRaises(GeneratorError):
            Settings.from_dict({'length': 'много'})

    def test_unknown_mode_in_profile_rejected(self):
        with self.assertRaises(GeneratorError):
            Settings.from_dict({'mode': 'teleport'})


class TestSources(unittest.TestCase):
    """Проверка соблюдения требований безопасности исходного кода."""

    def test_no_weak_random_module(self):
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            'passforge')
        for name in os.listdir(path):
            if not name.endswith('.py'):
                continue
            with open(os.path.join(path, name), encoding='utf-8') as handle:
                text = handle.read()
            self.assertNotIn('import random', text,
                             'модуль random не должен использоваться: %s' % name)
            self.assertNotIn('from random', text,
                             'модуль random не должен использоваться: %s' % name)


if __name__ == '__main__':
    unittest.main()
