"""Saves each result as results.json (for Umbral) and report.md (for people)."""

import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime

from checks.nmap import Port

from .priority import CLEAR_LEAD, Finding


class NoResult(Exception):
    """There is nothing saved for that machine."""


@dataclass
class Result:
    """Everything known about a machine after a scan."""
    ip: str
    ports: list
    findings: list
    warnings: list
    seconds: int = 0
    date: str = field(default_factory=lambda: f"{datetime.now():%Y-%m-%d %H:%M}")


def prepare(machine):
    """Creates results/IP/raw and deletes the files of the previous scan."""
    raw = machine / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    for file in (machine / "report.md", machine / "results.json", *raw.iterdir()):
        if file.is_file():
            file.unlink()
    return raw


def save(result, machine):
    (machine / "results.json").write_text(
        json.dumps(asdict(result), indent=2, ensure_ascii=False), "utf-8")
    (machine / "report.md").write_text(report(result), "utf-8")


def load(machine):
    try:
        data = json.loads((machine / "results.json").read_text("utf-8"))
        data["ports"] = [Port(**one) for one in data["ports"]]
        data["findings"] = [Finding(**one) for one in data["findings"]]
        return Result(**data)
    except FileNotFoundError:
        raise NoResult(f"{machine.name} has no saved result. Run: umbral {machine.name}")
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise NoResult(f"the saved result of {machine.name} cannot be read: {error}")


def load_all(folder):
    return [load(file.parent) for file in sorted(folder.glob("*/results.json"))]


def escape(text):
    """Stops a text from the machine from becoming a link or HTML in the report."""
    return re.sub(r"([\\`*_\[\]<>|!#&~])", r"\\\1", text)


def report(result):
    """Writes the report as Markdown."""
    systems = sorted({port.system for port in result.ports if port.system})
    lines = [
        f"# Report for {result.ip}", "",
        f"- Date: {result.date}",
        f"- Open TCP ports: {len(result.ports)}",
        f"- System, according to Nmap: {escape(', '.join(systems)) or 'unknown'}", "",
        "## Where to start", "",
    ]
    if result.findings[0].points < CLEAR_LEAD:
        lines += ["There is no clear lead. This is the recommended order.", ""]
    for position, one in enumerate(result.findings, 1):
        lines += [
            f"{position}. **{one.level} · port {one.port}, {escape(one.service)}**: {escape(one.text)}",
            f"   - Why: {one.why}",
            f"   - Next step: {one.next_step}",
        ]
        if one.command:
            # Two backticks, because a machine's text could carry one.
            lines.append(f"   - Command: `` {one.command.replace('``', '')} ``")

    lines += ["", "## Nmap summary", "",
              "| Port | Service | Version | Encrypted |", "|---|---|---|---|"]
    for port in result.ports:
        lines.append(f"| {port.number} | {escape(port.service)} | "
                     f"{escape(port.version) or '-'} | {'yes' if port.encrypted else 'no'} |")

    if result.warnings:
        lines += ["", "## Warnings", ""] + [f"- {escape(warning)}" for warning in result.warnings]
    lines += ["", "## What was not checked", "",
              "- UDP ports.", "- Passwords: Umbral does no brute force.",
              "- Nothing was exploited. Nuclei findings have to be confirmed by hand.",
              "", "The full output of every tool is in `raw/`.", ""]
    return "\n".join(lines)
