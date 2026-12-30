"""Checks that the output of each tool is read well."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from checks import ffuf, nmap, nuclei, smb
from core import runner

DATA = Path(__file__).parent / "data"
SITE = "http://10.10.10.5"


class NmapTest(unittest.TestCase):
    def test_reads_only_open_ports_in_order(self):
        ftp, https, odd = nmap.read_xml(DATA / "nmap.xml")
        self.assertEqual((ftp.number, ftp.version, ftp.system), (21, "vsftpd 2.3.4", "Unix"))
        self.assertTrue(https.is_web and https.encrypted)
        self.assertEqual((odd.number, odd.service), (9999, "unknown"))

    def test_broken_xml_gives_a_clear_error(self):
        with self.assertRaises(nmap.NmapError):
            nmap.read_xml(Path(__file__))


class NucleiTest(unittest.TestCase):
    def line(self, name, severity, place=SITE + "/x"):
        return json.dumps({"info": {"name": name, "severity": severity}, "matched-at": place})

    def test_groups_and_skips_broken_lines(self):
        text = "\n".join([self.line("Flaw", "high"), self.line("Flaw", "high"), "{broken",
                          self.line("nginx", "info")])
        self.assertEqual([one.rule for one in nuclei.read(text, 80, SITE)],
                         ["nuclei_high", "nuclei_info"])

    def test_suggests_no_command_for_another_site(self):
        for place, expected in ((SITE + "/x", f"curl -ik {SITE}/x"),
                                ("http://10.10.10.50/x", ""), ("http://other.com/", "")):
            finding = nuclei.read(self.line("Flaw", "high", place), 80, SITE)[0]
            self.assertEqual(finding.command, expected)

    def test_drops_what_changes_data(self):
        for text in ("  - method: POST", "      - |\n        PUT /x HTTP/1.1",
                     "    - raw:\n      - |-\n        DELETE /x HTTP/1.1"):
            self.assertFalse(nuclei.is_safe(text), text)

    def test_drops_what_goes_to_another_site(self):
        start = "  - method: GET\n    path:\n      - "
        self.assertFalse(nuclei.is_safe(start + '"https://api.github.com/user"\n'))
        self.assertTrue(nuclei.is_safe(start + '"{{BaseURL}}/.git/config"\n'))


class OtherToolsTest(unittest.TestCase):
    def test_smb_drops_the_internal_shares(self):
        text = "Disk|public|photos\nDisk|C$|\nIPC|IPC$|\nDisk|My data|\n"
        self.assertEqual(smb.read_shares(text), ["public", "My data"])

    def test_a_share_name_cannot_run_anything(self):
        evil = "a; rm -rf ~"
        with patch("checks.smb.smbclient", return_value=(True, f"Disk|{evil}|\n")):
            finding = smb.check("10.10.10.5", nmap.Port(445, "microsoft-ds"), Path("."))[0]
        self.assertIn("'//10.10.10.5/a; rm -rf ~'", finding.command)

    def test_sensitive_paths(self):
        self.assertTrue(ffuf.is_sensitive("Backup.zip"))
        self.assertFalse(ffuf.is_sensitive("images"))


class RunnerTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.log = Path(folder.name) / "output.txt"

    def test_says_when_the_tool_is_missing(self):
        with self.assertRaisesRegex(runner.ToolError, "no-such-tool is missing"):
            runner.run(["no-such-tool"], 5, self.log)

    def test_cuts_when_it_takes_too_long(self):
        with self.assertRaisesRegex(runner.ToolError, "more than"):
            runner.run(["sleep", "5"], 1, self.log)

    def test_runs_no_commands_hidden_in_a_text(self):
        runner.run(["echo", "hello; echo sneaked"], 5, self.log)
        self.assertEqual(self.log.read_text(), "hello; echo sneaked\n")


if __name__ == "__main__":
    unittest.main()
