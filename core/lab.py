"""umbral lab up / down: turns the practice machine on or off with Docker."""

import os
import subprocess

from .system import docker_packages, install_command


def has_compose():
    """Asks Docker for its "compose" part, which some systems install separately."""
    try:
        return subprocess.run(["docker", "compose", "version"], capture_output=True).returncode == 0
    except FileNotFoundError:
        return False


def switch(action, compose_file):
    if not has_compose():
        print("Docker or Docker Compose is missing. To install both:")
        print("  " + install_command(docker_packages()))
        return 1
    command = ["docker", "compose", "-f", str(compose_file), action]
    if action == "up":
        command += ["--detach", "--build", "--wait"]
    if os.geteuid() != 0:
        command.insert(0, "sudo")  # Docker needs administrator rights
    code = subprocess.run(command).returncode
    if code != 0:
        print("Docker failed. Is it running? Try: sudo systemctl start docker")
    elif action == "up":
        print("\nThe practice machine is on. Now run: umbral 172.30.99.10")
    return code
