"""Knows how programs are installed on each Linux, to give the exact command."""

import platform
import shutil

# The package that brings "docker compose" has a different name on each system.
DOCKER = {"arch": "docker docker-compose", "ubuntu": "docker.io docker-compose-v2"}


def install_command(packages):
    if shutil.which("pacman"):
        return f"sudo pacman -S --needed {packages}"
    if shutil.which("apt"):
        return f"sudo apt install {packages}"
    return f"install with your package manager: {packages}"


def docker_packages():
    """Debian and Kali share the same names, so they are the usual case."""
    try:
        name = platform.freedesktop_os_release().get("ID", "")
    except OSError:
        name = ""
    return DOCKER.get(name, "docker.io docker-compose")
