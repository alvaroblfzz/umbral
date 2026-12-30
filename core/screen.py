"""Cleans texts and shows the result in the terminal, with a colour per level."""

import os
import sys
import unicodedata

from .priority import CLEAR_LEAD, LEVELS, best_per_port

COLORS = {"HIGH": "1;31", "MEDIUM": "1;33", "LOW": "36", "INFO": "90",  # red, yellow, cyan, grey
          "good": "1;32", "title": "1"}
use_color = False


def set_color(choice):
    """auto: colours only in a terminal, and never if NO_COLOR is set."""
    global use_color
    automatic = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    use_color = choice == "always" or (choice == "auto" and automatic)


def paint(text, color):
    return f"\033[{COLORS[color]}m{text}\033[0m" if use_color else text


def clean(text, maximum=80):
    """Removes invisible characters and shortens.

    The machine being analysed could send codes that wipe the screen or hide
    text. All of them are "control" characters (Unicode category C).
    """
    visible = "".join(" " if unicodedata.category(letter)[0] in "CZ" else letter
                      for letter in str(text))
    visible = " ".join(visible.split())
    return visible if len(visible) <= maximum else visible[:maximum - 1] + "…"


def step(text):
    """Says what is being done, so that it does not look frozen."""
    print(f"[*] {text}...", file=sys.stderr, flush=True)


def show(result, everything=False):
    best = best_per_port(result.findings)
    levels = {one.port: one.level for one in best}
    first = best[0]
    clear = first.points >= CLEAR_LEAD

    print("\n" + paint(f"{result.ip}: {len(result.ports)} open ports", "title")
          + f"  ({result.date}, {result.seconds // 60} min {result.seconds % 60} s)\n")
    print(paint(f"{'PORT':<7}{'LEVEL':<8}{'SERVICE':<13}WHAT WAS FOUND", "title"))
    for one in result.findings if everything else best:
        arrow = paint("    <- START HERE", "good") if one is first and clear else ""
        print(paint(f"{one.port:<7}{one.level:<8}{one.service[:12]:<13}", one.level)
              + clean(one.text, 100) + arrow)

    if clear:
        print("\n" + paint(f"Start with port {first.port}", "title"))
        print(f"  Why:  {first.why}")
        print(f"  Next: {first.next_step}")
        if first.command:
            print(f"  Try:  {paint(first.command, 'good')}")
    else:
        print("\nThere is no clear lead. Start with the first one on the list.")

    print("\n" + paint("What Nmap saw", "title"))
    for port in result.ports:
        print(paint(f"  {port.number:<7}{port.service:<15}", levels[port.number])
              + (port.version or "-"))
    print("\nLevels: " + "  ".join(paint(name, name) for name, _ in LEVELS))
    for warning in result.warnings:
        print(f"\n{paint('WARNING', 'MEDIUM')}: {clean(warning, 200)}")


def show_list(saved):
    if not saved:
        print("Nothing analysed yet. Try: umbral 172.30.99.10")
        return
    print(paint(f"{'MACHINE':<17}{'DATE':<18}{'PORTS':<7}START WITH", "title"))
    for result in saved:
        first = result.findings[0]
        print(f"{result.ip:<17}{result.date:<18}{len(result.ports):<7}"
              + paint(f"{first.port} {first.service}", first.level) + f": {clean(first.text, 60)}")
