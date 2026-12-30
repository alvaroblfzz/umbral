"""Runs ffuf to discover folders and files of a website."""

import json
from pathlib import Path

from core.runner import ToolError, run
from core.screen import clean

WORDLIST = Path(__file__).resolve().parent.parent / "wordlists" / "paths.txt"

# A path with one of these words deserves an earlier look.
SENSITIVE = ("backup", "copia", ".git", ".env", ".svn", "admin", "config", "database",
             "dump", ".sql", ".zip", ".tar", ".bak", "secret", "private", "phpinfo",
             "upload", "phpmyadmin", "manager", "credential", "password", ".ssh", ".htpasswd")


def is_sensitive(path):
    return any(word in path.lower() for word in SENSITIVE)


def search(url, number, raw):
    """Returns a list of pairs (path, response code)."""
    file = raw / f"ffuf-{number}.json"
    code = run([
        "ffuf", "-u", f"{url}/FUZZ", "-w", str(WORDLIST),
        "-ac",                         # drops the error pages that repeat
        "-t", "10", "-rate", "50",     # at most 50 requests per second
        "-maxtime", "300", "-noninteractive", "-s",
        "-of", "json", "-o", str(file),
    ], 6 * 60, raw / f"ffuf-{number}.txt")
    try:
        data = json.loads(file.read_text("utf-8", errors="replace"))
    except (OSError, ValueError):
        raise ToolError(f"ffuf did not finish well (code {code})")
    return sorted((clean(one["input"]["FUZZ"], 60), int(one["status"]))
                  for one in data.get("results") or [])
