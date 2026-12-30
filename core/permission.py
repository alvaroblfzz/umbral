"""Decides whether an IP may be touched. The most important part of Umbral."""

import ipaddress
import re
import socket


class NotAllowed(Exception):
    """The IP or the name is not valid here: stop."""


def read_ip(text):
    """Turns a text into a real IPv4 address, or stops."""
    try:
        return str(ipaddress.IPv4Address(text.strip()))
    except ValueError:
        raise NotAllowed(f"'{text}' is not a valid IP, such as 10.10.10.5")


def read_allowed(file):
    """Returns the IPs in the file, without comments or empty lines."""
    if not file.is_file():
        raise NotAllowed(f"{file} does not exist. Copy it from allowed.example.txt")
    allowed = set()
    # utf-8-sig also accepts files saved with Windows Notepad.
    for number, line in enumerate(file.read_text("utf-8-sig").splitlines(), 1):
        text = line.split("#")[0].strip()
        if not text:
            continue
        try:
            allowed.add(read_ip(text))
        except NotAllowed:
            raise NotAllowed(f"line {number} of {file.name} is not an IP: {text}")
    return allowed


def check_ip(text, file):
    """Returns the IP if it is valid and allowed. If not, it stops."""
    ip = read_ip(text)
    if ip not in read_allowed(file):
        raise NotAllowed(f"{ip} is not in {file.name}. If you have permission to test it, "
                         f"run: umbral allow {ip}")
    return ip


def check_host(name, ip):
    """Accepts a name such as machine.htb only if it points to the allowed IP."""
    name = name.strip().lower()
    if not re.fullmatch(r"[a-z0-9]([a-z0-9.-]{0,251}[a-z0-9])?", name):
        raise NotAllowed(f"'{name}' is not a valid name")
    try:
        targets = {entry[4][0] for entry in socket.getaddrinfo(name, None)}
    except (OSError, UnicodeError):
        targets = set()
    if targets != {ip}:
        raise NotAllowed(f"{name} does not point to {ip}. Add the line '{ip} {name}' to /etc/hosts")
    return name


def allow(text, file):
    """Adds an IP to the list, but only after the person says they have permission."""
    ip = read_ip(text)
    if file.is_file() and ip in read_allowed(file):
        print(f"{ip} was already in {file.name}")
        return
    try:
        answer = input(f"Do you have permission to test {ip}? Type yes: ")
    except EOFError:
        answer = ""
    if answer.strip().lower() != "yes":
        raise NotAllowed("nothing was added")
    # Starts on a new line, in case the last one was left without its line break.
    with open(file, "a", encoding="utf-8") as output:
        output.write(f"\n{ip}\n")
    print(f"Added. Now run: umbral {ip}")
