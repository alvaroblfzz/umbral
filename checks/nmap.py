"""Finds the open ports with Nmap and reads its XML output."""

import xml.etree.ElementTree as ET
from dataclasses import dataclass

from core.runner import ToolError, run
from core.screen import clean, step


class NmapError(Exception):
    """Without Nmap there is nothing to work with."""


@dataclass
class Port:
    """What Nmap knows about an open port."""
    number: int
    service: str = "unknown"
    version: str = ""
    system: str = ""
    encrypted: bool = False  # True if it uses TLS, such as https

    @property
    def is_web(self):
        # 5985 and 47001 speak HTTP, but they are Windows administration (WinRM).
        return self.service.startswith("http") and self.number not in (5985, 47001)

    @property
    def is_smb(self):
        return self.service in ("microsoft-ds", "netbios-ssn", "smb")


def read_xml(file):
    """Turns Nmap's XML into a list of open ports."""
    try:
        root = ET.parse(file).getroot()
    except (ET.ParseError, OSError) as error:
        raise NmapError(f"Nmap's output cannot be read: {error}")

    ports = []
    for item in root.iter("port"):
        if item.find("state").get("state") != "open":
            continue
        port = Port(int(item.get("portid")))
        service = item.find("service")
        if service is not None:
            port.service = clean(service.get("name", "unknown"), 30)
            parts = [service.get(key, "") for key in ("product", "version", "extrainfo")]
            port.version = clean(" ".join(filter(None, parts)), 90)
            port.system = clean(service.get("ostype", ""), 30)
            port.encrypted = service.get("tunnel") == "ssl" or port.service.startswith("https")
        ports.append(port)
    return sorted(ports, key=lambda port: port.number)


def launch(ip, raw, name, options, seconds):
    """Runs Nmap once and returns the ports it finds."""
    file = raw / f"{name}.xml"
    # -sT: normal connection, needs no sudo.  -n: asks no DNS server.
    # -Pn: does not wait for a ping reply, because many machines never answer.
    command = ["nmap", "-sT", "-Pn", "-n", *options, "-oX", str(file), ip]
    try:
        code = run(command, seconds, raw / f"{name}.txt")
    except ToolError as error:
        raise NmapError(str(error))
    if code != 0:
        raise NmapError(f"Nmap failed; look at {raw / (name + '.txt')}")
    return read_xml(file)


def scan(ip, raw, fast=False):
    """First finds which ports are open, then asks only those for their version."""
    which = ["--top-ports", "1000"] if fast else ["-p-"]
    step("Nmap: looking for open ports" + ("" if fast else " (may take minutes)"))
    found = launch(ip, raw, "nmap-ports", [*which, "-T4"], 30 * 60)
    if not found:
        raise NmapError("there are no open ports. Is the machine on, and can you reach it?")

    numbers = ",".join(str(port.number) for port in found)
    step(f"Nmap: reading the versions of {numbers}")
    return launch(ip, raw, "nmap-versions", ["-p", numbers, "-sV"], 15 * 60) or found
