"""umbral check: says what is installed and how to fix what is missing."""

import shutil

from checks.nuclei import TEMPLATES

from .permission import NotAllowed, read_allowed
from .screen import paint
from .system import install_command

FIXES = {
    "nmap": install_command("nmap"),
    "smbclient": install_command("smbclient"),
    "ffuf": "bash install.sh",
    "nuclei": "bash install.sh",
}


def check(allowed_file):
    """Checks everything, changes nothing. Returns 1 if something is missing."""
    checks = [(tool, bool(shutil.which(tool)), fix) for tool, fix in FIXES.items()]
    checks.append(("Nuclei templates", TEMPLATES.is_dir(), "bash install.sh"))
    try:
        amount = len(read_allowed(allowed_file))
        checks.append((f"allowed.txt ({amount} IPs)", True, ""))
    except NotAllowed as error:
        checks.append((f"allowed.txt: {error}", False, "cp allowed.example.txt allowed.txt"))

    for name, good, fix in checks:
        print((paint("[OK]", "good") if good else paint("[X] ", "HIGH")) + f" {name}")
        if not good:
            print(f"       -> {fix}")
    missing = sum(not good for _, good, _ in checks)
    print(f"\n{missing} to fix." if missing else "\nEverything is ready.")
    return 1 if missing else 0
