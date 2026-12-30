"""Checks which Windows shared folders (SMB) can be seen without a password."""

import re
import shlex

from core.priority import Finding
from core.runner import run
from core.screen import clean, step


def smbclient(port, options, log):
    """Runs smbclient with no user or password. Returns whether it worked, and the text."""
    code = run(["smbclient", *options, "-N", "-U", "%", "-t", "10",
                "-p", str(port.number), "-s", "/dev/null"], 60, log)
    return code == 0, log.read_text("utf-8", errors="replace")


def read_shares(text):
    """Takes the names from lines such as: Disk|public|comment"""
    names = re.findall(r"^Disk\|([^|/\\]{1,80})\|", text, re.MULTILINE)
    # The ones ending in $ are internal to Windows (C$, ADMIN$).
    return [name for name in names if not name.endswith("$")][:20]


def check(ip, port, raw):
    step(f"SMB {port.number}: looking for shared folders")
    worked, text = smbclient(port, ["-g", "-L", ip], raw / f"smb-{port.number}.txt")
    names = read_shares(text)
    if not worked or not names:
        return []

    # Seeing the name does not mean you can get in: try to list each one.
    open_shares = []
    for number, name in enumerate(names, 1):
        gets_in, _ = smbclient(port, [f"//{ip}/{name}", "-c", "ls"],
                               raw / f"smb-{port.number}-share{number}.txt")
        if gets_in:
            open_shares.append(clean(name, 40))

    if open_shares:
        # The machine chose that name: shlex.quote stops it from running anything
        # when you paste the command in your terminal.
        address = shlex.quote(f"//{ip}/{open_shares[0]}")
        return [Finding(port.number, "SMB", "smb_open",
                        "you can get in without a password: " + ", ".join(open_shares),
                        f"smbclient -N -p {port.number} {address} -c ls")]
    seen = ", ".join(clean(name, 40) for name in names)
    return [Finding(port.number, "SMB", "smb_visible",
                    "shows its shares, but does not let you in: " + seen)]
