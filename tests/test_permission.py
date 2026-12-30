"""The most important thing: an IP without permission is never accepted."""

import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from core import permission


class PermissionTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "allowed.txt"
        self.file.write_text("# my machines\n\n10.10.10.5  # lab\n", "utf-8")

    def test_accepts_an_allowed_ip(self):
        self.assertEqual(permission.check_ip("10.10.10.5", self.file), "10.10.10.5")

    def test_rejects_everything_else(self):
        for text in ("10.10.10.6", "10.10.10.50", "10.10.10.5/24", "10.10.10.5; ls",
                     "-oN", "", "machine.htb", "010.10.10.5"):
            with self.subTest(text), self.assertRaises(permission.NotAllowed):
                permission.check_ip(text, self.file)

    def test_stops_without_the_file(self):
        with self.assertRaises(permission.NotAllowed):
            permission.check_ip("10.10.10.5", self.file.with_name("missing.txt"))

    def test_stops_on_a_badly_written_line(self):
        self.file.write_text("10.10.10.5\n10.10.10.0/24\n", "utf-8")
        with self.assertRaises(permission.NotAllowed):
            permission.check_ip("10.10.10.5", self.file)

    def test_file_saved_with_notepad(self):
        self.file.write_bytes(b"\xef\xbb\xbf10.10.10.5\r\n")
        self.assertEqual(permission.check_ip("10.10.10.5", self.file), "10.10.10.5")

    def test_a_name_only_if_it_points_to_the_ip(self):
        with patch("core.permission.socket.getaddrinfo") as lookup:
            lookup.return_value = [(0, 0, 0, "", ("10.10.10.5", 0))]
            self.assertEqual(permission.check_host("Machine.htb", "10.10.10.5"), "machine.htb")
            lookup.return_value = [(0, 0, 0, "", ("10.10.10.6", 0))]
            with self.assertRaises(permission.NotAllowed):
                permission.check_host("machine.htb", "10.10.10.5")
            with self.assertRaises(permission.NotAllowed):
                permission.check_host("--config", "10.10.10.5")

    def allow(self, answer):
        with patch("builtins.input", return_value=answer), redirect_stdout(StringIO()):
            permission.allow("10.10.10.6", self.file)

    def test_allow_adds_only_after_a_yes(self):
        for answer in ("", "no", "y"):
            with self.subTest(answer), self.assertRaises(permission.NotAllowed):
                self.allow(answer)
        self.assertNotIn("10.10.10.6", permission.read_allowed(self.file))
        self.allow("yes")
        self.assertEqual(permission.read_allowed(self.file), {"10.10.10.5", "10.10.10.6"})


if __name__ == "__main__":
    unittest.main()
