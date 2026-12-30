"""Decides which findings look most promising, and explains why."""

from dataclasses import dataclass

# rule: (points, why it matters, what to do by hand)
# The points are an opinion. To change the order, just change them.
RULES = {
    "famous_version": (95, "That version has a serious and very well-known flaw.",
                       "Confirm the version and read about that flaw."),
    "nuclei_critical": (90, "Nuclei rates it as a critical flaw.",
                        "Confirm it by hand: it may be a false alarm."),
    "ftp_anonymous": (85, "You can get in right now, with no user or password.",
                      "Log in as anonymous and look at the files."),
    "smb_open": (85, "Files can be read without a password.",
                 "Look through the share for passwords or backups."),
    "nuclei_high": (80, "Nuclei rates it as a high flaw.",
                    "Confirm it by hand: it may be a false alarm."),
    "web_sensitive": (75, "Names like that often hold backups, keys or admin panels.",
                      "Open it and look at what is inside."),
    "no_password": (65, "This service is sometimes left without a password.",
                    "Check by hand whether it asks for one."),
    "nuclei_medium": (60, "Nuclei rates it as a medium flaw.",
                      "Confirm it by hand: it may be a false alarm."),
    "web_name": (55, "The website only works with its name.",
                 "Add the name to /etc/hosts and scan again with --host."),
    "smb_visible": (45, "It gives away names, but you need a user.",
                    "Keep it for when you have a user and a password."),
    "web_closed": (40, "Something sensitive is there, but it is protected.",
                   "Come back if you find a user."),
    "web_paths": (35, "Parts of the website you cannot see at first sight.",
                  "Visit them with the browser."),
    "web_home": (30, "A website always gives you a lot to look at.",
                 "Browse it and read the page source."),
    "nuclei_low": (25, "Nuclei rates it as a low flaw.", "Leave it for the end."),
    "nuclei_info": (15, "These are facts, not flaws.", "Use them to know the technology."),
    "basic": (10, "Only the service and its version are known.",
              "Check whether that version has known flaws."),
}

# Each level has a name (and a colour, in screen.py) and starts at these points.
LEVELS = (("HIGH", 75), ("MEDIUM", 50), ("LOW", 25), ("INFO", 0))

# From these points on, there is a clear lead to start with.
CLEAR_LEAD = 50

# Versions with famous flaws in practice labs. This does not replace a search.
FAMOUS_VERSIONS = {
    "vsftpd 2.3.4": "backdoor, CVE-2011-2523",
    "ProFTPD 1.3.5": "file copy with mod_copy, CVE-2015-3306",
    "Samba smbd 3.0.20": "command execution, CVE-2007-2447",
    "Apache httpd 2.4.49": "file reading, CVE-2021-41773",
    "Apache httpd 2.4.50": "file reading, CVE-2021-42013",
}

NO_PASSWORD = ("redis", "mongodb", "mongod", "memcached", "memcache", "elasticsearch",
               "nfs", "rsync", "vnc", "x11", "docker")

NAMES = {"ftp": "FTP", "ssh": "SSH", "microsoft-ds": "SMB", "netbios-ssn": "SMB",
         "domain": "DNS", "mysql": "MySQL", "ms-wbt-server": "RDP", "smtp": "Mail"}


@dataclass
class Finding:
    """One thing found on a port. The rule says how much it matters."""
    port: int
    service: str
    rule: str
    text: str
    command: str = ""  # what to type to look at it by hand

    @property
    def points(self):
        return RULES[self.rule][0]

    @property
    def why(self):
        return RULES[self.rule][1]

    @property
    def next_step(self):
        return RULES[self.rule][2]

    @property
    def level(self):
        return next(name for name, minimum in LEVELS if self.points >= minimum)

    @classmethod
    def from_nmap(cls, port):
        """Creates the basic finding of a port from what Nmap said."""
        name = "Web" if port.is_web else NAMES.get(port.service, port.service)
        for version, flaw in FAMOUS_VERSIONS.items():
            # The final space avoids mistaking 1.3.50 for 1.3.5.
            if (port.version + " ").startswith(version + " "):
                return cls(port.number, name, "famous_version", f"{version}: possible {flaw}")
        rule = "no_password" if port.service in NO_PASSWORD else "basic"
        return cls(port.number, name, rule, port.version or "unknown version")


def rank(findings):
    """From more to fewer points. On a tie, the lowest port goes first.

    The basic Nmap line is dropped when something better is known about that
    port: its version is already in the Nmap summary.
    """
    with_lead = {one.port for one in findings if one.rule != "basic"}
    useful = [one for one in findings if one.rule != "basic" or one.port not in with_lead]
    return sorted(useful, key=lambda one: (-one.points, one.port))


def best_per_port(ranked):
    """Keeps only the most promising finding of each port."""
    best = {}
    for finding in ranked:
        best.setdefault(finding.port, finding)
    return list(best.values())
