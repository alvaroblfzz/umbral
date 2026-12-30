"""Runs the external tools safely. Every scan tool is started from here."""

import os
import shutil
import subprocess


class ToolError(Exception):
    """The tool is missing, took too long or failed."""


def run(command, seconds, log):
    """Runs a tool and saves what it prints in the file log.

    command is a list, such as ["nmap", "-p-", "10.10.10.5"]. Without
    shell=True, nobody can sneak a second command inside a text.
    """
    if not shutil.which(command[0]):
        raise ToolError(f"{command[0]} is missing: run 'umbral check'")

    # No proxy: everything goes straight to the machine, not through another computer.
    environment = {key: value for key, value in os.environ.items()
                   if not key.lower().endswith("_proxy")}
    environment["LC_ALL"] = "C"  # messages always in English, so they can be read

    with open(log, "wb") as output:
        try:
            result = subprocess.run(
                command, stdin=subprocess.DEVNULL, stdout=output,
                stderr=subprocess.STDOUT, timeout=seconds, env=environment)
        except subprocess.TimeoutExpired:
            raise ToolError(f"{command[0]} took more than {seconds} seconds")
    return result.returncode
