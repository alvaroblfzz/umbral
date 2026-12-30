"""Runs Nuclei to look for known flaws, without the dangerous tests."""

import json
import re
import shlex
from pathlib import Path

from core.priority import Finding
from core.runner import ToolError, run
from core.screen import clean

TEMPLATES = Path.home() / "nuclei-templates" / "http"
FOLDERS = ("exposures", "misconfiguration", "exposed-panels", "technologies",
            "cves", "vulnerabilities")

# Kinds of test that really attack or could bring the service down: out.
EXCLUDED = ("dos,intrusive,fuzz,bruteforce,brute-force,default-login,authenticated,rce,"
             "cmdi,injection,sqli,time-based-sqli,lfi,traversal,fileupload,file-upload,"
             "ssti,deserialization,xxe,ssrf,oast,oob,jndi")

# These requests can change data. Umbral only wants to read.
CHANGES_DATA = re.compile(r"^[\s\-|]*(method:\s*)?[\"']?(POST|PUT|PATCH|DELETE|PURGE)\b", re.MULTILINE)

# These templates carry the address of another server (for example, to try a
# key on GitHub). Out: only the allowed IP is touched.
OTHER_SITE = re.compile(r"path:[ ]*\n(?:\s*- .*\n)*?\s*- *[\"']?https?://(?!\{\{)"
                        r"|^\s*@?Host: *(?!.*\{\{)|^\s*(GET|HEAD) https?://(?!\{\{)",
                        re.MULTILINE)

LEVELS = {"critical": "nuclei_critical", "high": "nuclei_high",
           "medium": "nuclei_medium", "low": "nuclei_low"}


def is_safe(text):
    return not CHANGES_DATA.search(text) and not OTHER_SITE.search(text)


def choose_templates(target):
    """Writes to a file the list of templates that only read and stay on the IP."""
    chosen = [str(template) for folder in FOLDERS
              for template in sorted((TEMPLATES / folder).rglob("*.yaml"))
              if is_safe(template.read_text("utf-8", errors="replace"))]
    if not chosen:
        raise ToolError("Nuclei has no templates: run bash install.sh")
    target.write_text("\n".join(chosen) + "\n", "utf-8")


def search(url, number, raw):
    listing = raw / "nuclei-templates.txt"
    choose_templates(listing)
    file = raw / f"nuclei-{number}.jsonl"
    code = run([
        "nuclei", "-u", url, "-t", str(listing), "-pt", "http", "-etags", EXCLUDED,
        "-ni",                      # no external servers
        "-dr",                      # does not follow redirects to other sites
        "-duc",                     # does not look for updates
        "-rl", "50", "-c", "10",    # at most 50 requests per second
        "-nc", "-or", "-ot", "-jsonl", "-o", str(file),
    ], 20 * 60, raw / f"nuclei-{number}.txt")
    if code != 0:
        raise ToolError(f"Nuclei did not finish well (code {code})")
    text = file.read_text("utf-8", errors="replace") if file.exists() else ""
    return read(text, number, url)


def read(text, number, url):
    """Turns each JSON line into a finding and groups the informative ones."""
    findings, details = {}, set()
    for line in text.splitlines():
        try:
            data = json.loads(line)
            name = clean(data["info"]["name"], 90)
            severity = data["info"].get("severity", "info")
            place = clean(data.get("matched-at", ""), 100)
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        if severity in LEVELS:
            # Only suggests a command for this same website, never for another one.
            command = f"curl -ik {shlex.quote(place)}" if place.startswith(url + "/") else ""
            # With the name as the key, the same flaw does not appear twice.
            findings.setdefault(name, Finding(
                number, "Web", LEVELS[severity], f"Nuclei: {name} at {place}", command))
        else:
            details.add(name)
    result = list(findings.values())
    if details:
        result.append(Finding(number, "Web", "nuclei_info",
                              "Nuclei, loose facts: " + ", ".join(sorted(details)[:15])))
    return result
