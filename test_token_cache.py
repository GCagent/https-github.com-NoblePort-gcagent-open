import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from token_cache import load_token, save_token


class CacheTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'private' / 'token.json'

    def test_write_and_read(self):
        credentials = Mock()
        credentials.to_json.return_value = '{"refresh_token":"fixture"}'
        reader = Mock()
        self.assertIsNone(load_token(self.path, reader))
        save_token(self.path, credentials)
        self.assertEqual(json.loads(self.path.read_text())['refresh_token'], 'fixture')
        if os.name == 'posix':
            self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        self.assertIs(load_token(self.path, reader), reader.return_value)
        reader.assert_called_once_with(str(self.path))

    def test_interrupted_refresh_preserves_old_cache(self):
        credentials = Mock()
        credentials.to_json.return_value = '{}'
        save_token(self.path, credentials)
        with patch('token_cache.os.replace', side_effect=OSError):
            with self.assertRaises(OSError):
                save_token(self.path, credentials)
        self.assertEqual(self.path.read_text(), '{}')
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_legacy_cache_never_deserialized(self):
        path = self.path.with_suffix('.pickle')
        path.parent.mkdir()
        path.write_bytes(b'legacy fixture')
        reader = Mock()
        self.assertIsNone(load_token(path, reader))
        reader.assert_not_called()
