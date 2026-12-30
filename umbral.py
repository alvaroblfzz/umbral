#!/usr/bin/env python3
"""umbral: looks at a machine you may test and tells you where to start."""

import argparse
import sys
import time
from pathlib import Path

from checks import ftp, nmap, smb, web
from core import doctor, lab, permission, results, screen
from core.priority import Finding, rank

FOLDER = Path(__file__).resolve().parent
ALLOWED = FOLDER / "allowed.txt"
RESULTS = FOLDER / "results"
COMMANDS = ("scan", "show", "list", "allow", "check", "lab")


def read_arguments(words):
    # "umbral 10.10.10.5" is short for "umbral scan 10.10.10.5".
    if words and words[0] not in COMMANDS and not words[0].startswith("-"):
        words = ["scan", *words]

    color = argparse.ArgumentParser(add_help=False)
    color.add_argument("--color", choices=("auto", "always", "never"), default="auto",
                       help="colours on screen (auto: only in a terminal)")

    parser = argparse.ArgumentParser(
        prog="umbral", description="Looks at a machine you may test and tells you where to start.",
        epilog="'umbral IP' is short for 'umbral scan IP'.")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    scan = commands.add_parser("scan", parents=[color], help="analyse a machine")
    scan.add_argument("ip", help="its IP, which must be in allowed.txt")
    scan.add_argument("--host", help="its web name, for example machine.htb")
    scan.add_argument("--fast", action="store_true", help="only the 1000 most common ports")
    scan.add_argument("--no-nuclei", action="store_true", help="skip Nuclei, the slowest part")

    show = commands.add_parser("show", parents=[color],
                               help="show a saved result again, without scanning")
    show.add_argument("ip")
    show.add_argument("--all", action="store_true", help="every finding, not only the best per port")

    commands.add_parser("list", parents=[color], help="list the machines already analysed")
    allow = commands.add_parser("allow", help="add an IP to allowed.txt (asks first)")
    allow.add_argument("ip")
    commands.add_parser("check", parents=[color], help="check that every tool is installed")
    practice = commands.add_parser("lab", help="turn the practice machine on or off")
    practice.add_argument("action", choices=("up", "down"))
    return parser.parse_args(words)


def run_checks(ip, ports, raw, options):
    """Runs the checks that fit each service."""
    findings, warnings = [], []
    # 139 and 445 are the same service (SMB): check only one, 445 if it is there.
    smb_port = max((port.number for port in ports if port.is_smb), default=None)
    for port in ports:
        # What Nmap said is written down for every port.
        findings.append(Finding.from_nmap(port))
        try:
            if port.service == "ftp":
                findings += ftp.check(ip, port)
            elif port.number == smb_port:
                findings += smb.check(ip, port, raw)
            elif port.is_web:
                findings += web.check(ip, port, raw, warnings, options.host, not options.no_nuclei)
        except Exception as error:  # one broken port must not stop the others
            warnings.append(f"Port {port.number}: check not finished ({error})")
    return findings, warnings


def scan(options):
    # 1. Permission. If anything is wrong it stops here, before sending a single packet.
    ip = permission.check_ip(options.ip, ALLOWED)
    if options.host:
        options.host = permission.check_host(options.host, ip)
    start = time.monotonic()
    raw = results.prepare(RESULTS / ip)

    # 2. Open ports.  3. The checks for each service.
    ports = nmap.scan(ip, raw, options.fast)
    findings, warnings = run_checks(ip, ports, raw, options)

    # 4. Order.  5. Save and show.
    result = results.Result(ip, ports, rank(findings), warnings, int(time.monotonic() - start))
    results.save(result, RESULTS / ip)
    screen.show(result)
    print(f"\nSaved in {RESULTS / ip}")


def main():
    options = read_arguments(sys.argv[1:])
    screen.set_color(getattr(options, "color", "auto"))
    try:
        if options.command == "scan":
            scan(options)
        elif options.command == "show":
            ip = permission.read_ip(options.ip)  # also stops paths such as ../../etc
            screen.show(results.load(RESULTS / ip), options.all)
        elif options.command == "list":
            screen.show_list(results.load_all(RESULTS))
        elif options.command == "allow":
            permission.allow(options.ip, ALLOWED)
        elif options.command == "check":
            return doctor.check(ALLOWED)
        elif options.command == "lab":
            return lab.switch(options.action, FOLDER / "lab" / "compose.yaml")
    except (permission.NotAllowed, nmap.NmapError, results.NoResult) as error:
        print(f"STOPPED: {screen.clean(error, 400)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nCancelled with Ctrl+C.", file=sys.stderr)
        sys.exit(130)
