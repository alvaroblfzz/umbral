"""Checks whether an FTP server lets you in without a password. It only looks."""

import ftplib
import time

from core.priority import Finding
from core.screen import clean, step

MAX_FILES = 20


def check(ip, port):
    step(f"FTP {port.number}: trying anonymous access")
    connection = ftplib.FTP(timeout=10)
    try:
        connection.connect(ip, port.number)
        connection.login()  # with no data, Python logs in as "anonymous"
    except ftplib.error_perm:
        return []  # the machine said no
    else:
        files = list_files(connection)
    finally:
        connection.close()

    text = "lets you in without a password"
    if files:
        text += "; files: " + ", ".join(files[:5])
    return [Finding(port.number, "FTP", "ftp_anonymous", text, f"curl ftp://{ip}:{port.number}/")]


def list_files(connection):
    """Writes down the first names. If it cannot list, returns what it has."""
    files = []
    limit = time.monotonic() + 20

    def write_down(line):
        files.append(clean(line, 40))
        # The machine could send an endless list: cut it.
        if len(files) >= MAX_FILES or time.monotonic() > limit:
            raise EOFError

    try:
        connection.retrlines("NLST", write_down)
    except (ftplib.Error, OSError, EOFError):
        pass
    return files
