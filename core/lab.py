"""umbral lab up / down: turns the practice machine on or off with Docker."""

import os
import shutil
import subprocess


def switch(action, compose_file):
    if not shutil.which("docker"):
        print("Docker is missing: sudo pacman -S --needed docker docker-compose")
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
