"""Checks that each Linux gets its own install command."""

import unittest
from unittest.mock import patch

from core import system


class SystemTest(unittest.TestCase):
    def test_each_system_gets_its_command(self):
        cases = (("pacman", "arch", "sudo pacman -S --needed docker docker-compose"),
                 ("apt", "ubuntu", "sudo apt install docker.io docker-compose-v2"),
                 ("apt", "debian", "sudo apt install docker.io docker-compose"),
                 ("apt", "kali", "sudo apt install docker.io docker-compose"))
        for manager, name, expected in cases:
            with (self.subTest(name),
                  patch("core.system.shutil.which", lambda tool, one=manager: tool == one),
                  patch("core.system.platform.freedesktop_os_release", return_value={"ID": name})):
                self.assertEqual(system.install_command(system.docker_packages()), expected)

    def test_an_unknown_system_gets_the_names(self):
        with patch("core.system.shutil.which", return_value=None):
            self.assertIn("package manager: nmap", system.install_command("nmap"))


if __name__ == "__main__":
    unittest.main()
