"""Looks at a website: home page, folders (ffuf) and known flaws (Nuclei)."""

import html
import http.client
import re
import shlex
import ssl
import time
from urllib.parse import urljoin, urlsplit

from core.priority import Finding
from core.runner import ToolError
from core.screen import clean, step

from . import ffuf, nuclei


def fetch(ip, port, path="/", host=None):
    """Asks for a page. Always connects to the IP and follows no redirects."""
    if port.encrypted:
        # Labs use home-made certificates: they are not checked.
        connection = http.client.HTTPSConnection(
            ip, port.number, timeout=10, context=ssl._create_unverified_context())
    else:
        connection = http.client.HTTPConnection(ip, port.number, timeout=10)
    try:
        connection.request("GET", path, headers={"Host": address(ip, port, host),
                                                 "User-Agent": "umbral"})
        response = connection.getresponse()
        # Read little by little, with a maximum size and time.
        body, limit = b"", time.monotonic() + 20
        while len(body) < 200_000 and time.monotonic() < limit:
            piece = response.read1(20_000)
            if not piece:
                break
            body += piece
        return response, body.decode("utf-8", errors="replace")
    finally:
        connection.close()


def address(ip, port, host):
    """Returns the address, without the port if it is the usual one (80 or 443)."""
    usual = 443 if port.encrypted else 80
    return (host or ip) + ("" if port.number == usual else f":{port.number}")


def title(body):
    found = re.search(r"<title[^>]*>([^<]{0,300})", body, re.IGNORECASE)
    return clean(html.unescape(found.group(1)), 70) if found else ""


def check(ip, port, raw, warnings, host=None, with_nuclei=True):
    number = port.number
    url = f"{'https' if port.encrypted else 'http'}://{address(ip, port, host)}"
    step(f"Web {number}: looking at the home page")
    findings = home_page(ip, port, host, url)

    # If one tool fails it leaves a warning, and the other one still runs.
    try:
        step(f"Web {number}: looking for folders with ffuf")
        findings += sort_paths(ip, port, host, url, ffuf.search(url, number, raw))
    except ToolError as error:
        warnings.append(f"Web {number}: {error}")

    if with_nuclei:
        try:
            step(f"Web {number}: looking for known flaws with Nuclei (takes minutes)")
            findings += nuclei.search(url, number, raw)
        except ToolError as error:
            warnings.append(f"Web {number}: {error}")
    return findings


def home_page(ip, port, host, url):
    """Takes the title and the technology from the main page."""
    response, body = fetch(ip, port, "/", host)
    target = urljoin(url + "/", response.getheader("Location", ""))
    other = clean(urlsplit(target).hostname or "", 80)
    if other and other not in (ip, host):
        # It could be another machine: say so, but do not visit it.
        return [Finding(port.number, "Web", "web_name",
                        f"sends you to {other}, which was not visited")]

    facts = [f"title \"{title(body)}\"" if title(body) else f"code {response.status}"]
    facts += [clean(response.getheader(header), 50)
              for header in ("Server", "X-Powered-By") if response.getheader(header)]
    generator = re.search(r'<meta name="generator" content="([^"]{1,80})', body, re.IGNORECASE)
    if generator:
        facts.append(clean(generator.group(1), 50))
    return [Finding(port.number, "Web", "web_home", ", ".join(facts), f"curl -ik {url}/")]


def sort_paths(ip, port, host, url, paths):
    """Splits the paths into three piles: sensitive, protected and normal."""
    sensitive, closed, normal = [], [], []  # pairs (path, what to say about it)
    for path, code in paths:
        if not ffuf.is_sensitive(path):
            normal.append((path, f"/{path} ({code})"))
        elif code in (401, 403):
            closed.append((path, f"/{path} ({code})"))
        elif code in (301, 302, 307, 308) and lists_files(ip, port, host, path):
            # The most striking one goes first.
            sensitive.insert(0, (path + "/", f"/{path} (shows the list of its files)"))
        else:
            sensitive.append((path, f"/{path}"))

    piles = [("web_sensitive", "has ", sensitive),
             ("web_closed", "exists, but is protected: ", closed),
             ("web_paths", "other paths: ", normal)]
    return [Finding(port.number, "Web", rule, start + shorten([text for _, text in pile]),
                    f"curl -ik {shlex.quote(f'{url}/{pile[0][0]}')}")
            for rule, start, pile in piles if pile]


def lists_files(ip, port, host, path):
    """Checks whether a folder shows the list of its files."""
    _, body = fetch(ip, port, f"/{path}/", host)
    return title(body).startswith("Index of")


def shorten(items, maximum=15):
    left = len(items) - maximum
    return ", ".join(items[:maximum]) + (f" and {left} more" if left > 0 else "")
