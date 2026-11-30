"""Модульные тесты хранения профилей настроек."""
import json
import os
import shutil
import sys
import tempfile
import unittest
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from passforge.core import GeneratorError, Settings  # noqa: E402
from passforge.profiles import (  # noqa: E402
    default_profiles,
    delete_profile,
    get_profile,
    load_profiles,
    profiles_path,
    save_profile,
    write_profiles,
)


class TestProfiles(unittest.TestCase):
    """Проверка сохранения, загрузки и удаления профилей."""

    def setUp(self):
        self._dir = os.path.join(tempfile.gettempdir(),
                                 'passforge-test-' + uuid.uuid4().hex[:8])
        os.makedirs(self._dir, exist_ok=True)
        self.path = os.path.join(self._dir, 'profiles.json')

    def tearDown(self):
        shutil.rmtree(self._dir, ignore_errors=True)

    def test_default_profiles_count(self):
        self.assertEqual(len(default_profiles()), 4)

    def test_default_profiles_are_independent_copies(self):
        first = default_profiles()
        first['PIN'].length = 12
        self.assertEqual(default_profiles()['PIN'].length, 6)

    def test_missing_file_returns_defaults(self):
        profiles = load_profiles(self.path)
        self.assertIn('Сбалансированный', profiles)

    def test_save_and_load_roundtrip(self):
        settings = Settings(length=32, use_special=True, exclude_similar=True)
        save_profile('Тестовый', settings, self.path)
        loaded = load_profiles(self.path)
        self.assertEqual(loaded['Тестовый'], settings)

    def test_file_is_valid_json(self):
        save_profile('Тестовый', Settings(length=20), self.path)
        with open(self.path, encoding='utf-8') as handle:
            data = json.load(handle)
        self.assertEqual(data['version'], 1)
        self.assertIn('profiles', data)

    def test_overwrite_existing_profile(self):
        save_profile('Имя', Settings(length=10), self.path)
        save_profile('Имя', Settings(length=30), self.path)
        self.assertEqual(load_profiles(self.path)['Имя'].length, 30)

    def test_delete_existing_profile(self):
        save_profile('Временный', Settings(length=10), self.path)
        self.assertTrue(delete_profile('Временный', self.path))
        self.assertNotIn('Временный', load_profiles(self.path))

    def test_delete_missing_profile_returns_false(self):
        self.assertFalse(delete_profile('Нет такого', self.path))

    def test_get_profile_returns_settings(self):
        save_profile('Рабочий', Settings(length=18), self.path)
        self.assertEqual(get_profile('Рабочий', self.path).length, 18)

    def test_get_missing_profile_raises_error(self):
        with self.assertRaises(GeneratorError):
            get_profile('Нет такого', self.path)

    def test_empty_name_rejected(self):
        with self.assertRaises(GeneratorError):
            save_profile('   ', Settings(), self.path)

    def test_corrupted_file_raises_error(self):
        with open(self.path, 'w', encoding='utf-8') as handle:
            handle.write('{ это не json')
        with self.assertRaises(GeneratorError):
            load_profiles(self.path)

    def test_invalid_structure_raises_error(self):
        with open(self.path, 'w', encoding='utf-8') as handle:
            json.dump({'version': 1}, handle)
        with self.assertRaises(GeneratorError):
            load_profiles(self.path)

    def test_write_profiles_creates_directories(self):
        nested = os.path.join(self._dir, 'a', 'b', 'profiles.json')
        write_profiles(default_profiles(), nested)
        self.assertTrue(os.path.exists(nested))

    def test_profiles_path_uses_home_by_default(self):
        self.assertTrue(str(profiles_path()).endswith('profiles.json'))


if __name__ == '__main__':
    unittest.main()
