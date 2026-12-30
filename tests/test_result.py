"""Checks the order, the screen, the saved files and the home page of a website."""

import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import StringIO
from pathlib import Path

import umbral
from checks import web
from checks.nmap import Port
from core import results, screen
from core.priority import Finding, best_per_port, rank
from core.screen import clean


def example(text="nginx"):
    return results.Result("10.10.10.5", [Port(21, "ftp"), Port(80, "http", text)],
                          rank([Finding(80, "Web", "web_home", text),
                                Finding(21, "FTP", "ftp_anonymous", "open", "curl ftp://x")]), [])


class PriorityTest(unittest.TestCase):
    def test_orders_and_keeps_one_per_port(self):
        ranked = rank([Finding(22, "SSH", "basic", "OpenSSH"),
                       Finding(80, "Web", "web_home", "Shop"),
                       Finding(80, "Web", "web_sensitive", "has /backup"),
                       Finding(21, "FTP", "ftp_anonymous", "open")])
        self.assertEqual([one.port for one in ranked], [21, 80, 80, 22])
        self.assertEqual([one.level for one in best_per_port(ranked)], ["HIGH", "HIGH", "INFO"])

    def test_famous_version_must_be_exact(self):
        def rule(version):
            return Finding.from_nmap(Port(21, "ftp", version)).rule
        self.assertEqual(rule("vsftpd 2.3.4"), "famous_version")
        self.assertEqual(rule("vsftpd 2.3.40"), "basic")


class ScreenTest(unittest.TestCase):
    def printed(self, choice):
        output = StringIO()
        with redirect_stdout(output):
            screen.set_color(choice)
            screen.show(example())
        screen.set_color("never")
        return output.getvalue()

    def test_each_level_has_its_colour(self):
        text = self.printed("always")
        self.assertIn("\033[1;31m21 ", text)  # HIGH, red
        self.assertIn("\033[36m80 ", text)    # LOW, cyan

    def test_no_colour_codes_when_it_is_not_a_terminal(self):
        text = self.printed("auto")
        self.assertNotIn("\033", text)
        self.assertRegex(text, r"21 +HIGH +FTP .*START HERE")

    def test_removes_terminal_codes(self):
        self.assertEqual(clean("\x1b[2Jhello\r\n\u202eworld\x07"), "[2Jhello world")
        self.assertEqual(len(clean("a" * 500, 80)), 80)


class ResultsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.machine = Path(folder.name)

    def test_show_reads_back_what_scan_saved(self):
        results.save(example(), self.machine)
        self.assertEqual(results.load(self.machine), example())

    def test_no_result_or_a_broken_one_gives_a_clear_error(self):
        with self.assertRaisesRegex(results.NoResult, "no saved result"):
            results.load(self.machine)
        (self.machine / "results.json").write_text("{}")
        with self.assertRaisesRegex(results.NoResult, "cannot be read"):
            results.load(self.machine)

    def test_the_report_creates_no_links_or_html(self):
        text = results.report(example("<script>x</script> [click](http://evil) | end"))
        self.assertNotIn("<script>", text)
        self.assertNotIn("[click](", text)


class ArgumentsTest(unittest.TestCase):
    def test_the_ip_alone_is_a_scan(self):
        options = umbral.read_arguments(["10.10.10.5", "--fast"])
        self.assertEqual((options.command, options.ip, options.fast), ("scan", "10.10.10.5", True))


class Page(BaseHTTPRequestHandler):
    """A pretend server that only lives during the test."""
    target = None

    def do_GET(self):
        self.send_response(302 if self.target else 200)
        if self.target:
            self.send_header("Location", self.target)
        self.end_headers()
        self.wfile.write(b"<title>Shop &amp; m\xc3\xa1s</title>")

    def log_message(self, *data):
        pass


class WebTest(unittest.TestCase):
    def setUp(self):
        self.server = HTTPServer(("127.0.0.1", 0), Page)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.port = Port(self.server.server_port, "http")

    def home_page(self, target):
        Page.target = target
        return web.home_page("127.0.0.1", self.port, None, "http://127.0.0.1")[0]

    def test_reads_the_title(self):
        self.assertIn('"Shop & más"', self.home_page(None).text)

    def test_does_not_visit_another_site(self):
        finding = self.home_page("http://machine.htb/")
        self.assertEqual(finding.rule, "web_name")
        self.assertIn("machine.htb", finding.text)


if __name__ == "__main__":
    unittest.main()
