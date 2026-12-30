<h1 align="center">
  <img src="docs/img/banner.svg" alt="Umbral: scans a machine you may test and tells you where to start" width="100%">
</h1>

<p align="center">
  <a href="https://github.com/alvaroblfzz/umbral/actions/workflows/tests.yml"><img alt="tests" src="https://github.com/alvaroblfzz/umbral/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Platform: Arch, Kali, Ubuntu or Debian" src="https://img.shields.io/badge/platform-Arch%20%C2%B7%20Kali%20%C2%B7%20Ubuntu%20%C2%B7%20Debian-4ea1ff">
  <img alt="Python 3.11 or later, no libraries" src="https://img.shields.io/badge/python-3.11%2B%20%C2%B7%20no%20libraries-f5b94a">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>
</p>

<p align="center">
  <b><a href="#quick-start">Quick start</a></b> ·
  <a href="#commands">Commands</a> ·
  <a href="#reading-the-result">Reading the result</a> ·
  <a href="#what-it-checks">What it checks</a> ·
  <a href="#the-practice-lab">The practice lab</a> ·
  <a href="#requirements">Requirements</a> ·
  <a href="#how-it-is-built">How it is built</a> ·
  <a href="#how-it-is-tested">How it is tested</a> ·
  <a href="#status">Status</a>
  <br>
  <a href="docs/getting-started.md">Full guide</a> ·
  <a href="docs/how-it-works.md">How it works, file by file</a>
</p>

**Umbral** is a small terminal tool for the first step of a pentest: **reconnaissance**.
You give it the IP of a machine you may test. It runs **Nmap**, **ffuf** and **Nuclei**,
puts together what they find, and tells you **which port to start with, why, and the
command to look at it by hand**.

*Umbral* is Spanish for *threshold*: it finds the door, and you decide whether to walk
through it.

![Umbral analysing its practice lab](docs/img/demo.gif)

*A real scan of the practice lab. The waits are shortened: the whole scan takes about
three minutes.*

- **One answer, not three outputs.** Every port gets a level and a colour, from red
  (start here) to grey (nothing special), and the best one is marked `START HERE`.
- **It gives you the next command.** Ready to copy: `curl`, `smbclient`... You run it, so
  you see what is really there.
- **It never touches a machine by mistake.** It stops, before sending a single packet, if
  the IP is not in your `allowed.txt`.
- **It comes with its own target.** A practice machine in Docker, vulnerable on purpose,
  so you can try it two minutes after installing it.
- **Short enough to read.** Plain Python with no libraries, in small files, one job each.

> [!WARNING]
> **Only for machines you own or have written permission to test.** Umbral finds the way
> in, but exploits nothing: no brute force, no attacks, no attempt to hide.

## Quick start

You need a 64-bit Linux: **Arch**, **Kali**, **Ubuntu** or **Debian**. A virtual machine is
fine, and it is the way to use it from Windows. Every command goes in its terminal.

```mermaid
flowchart LR
  A["<b>1 · Programs</b><br/>pacman or apt"] --> B["<b>2 · Umbral</b><br/>git clone and<br/>install.sh"]
  B --> C["<b>3 · Practise</b><br/>turn on the lab<br/>and scan it"]
  C --> D["<b>4 · Use it</b><br/>allow an IP<br/>and scan it"]
```

**1. Install the programs it needs.** Only the block for your system:

<details open>
<summary><b>Arch Linux</b></summary>

```bash
sudo pacman -S --needed python nmap smbclient git curl unzip docker docker-compose
```

If it gives a 404 error, see [If something fails](docs/getting-started.md#8-if-something-fails).

</details>

<details open>
<summary><b>Kali Linux</b></summary>

```bash
sudo apt update
sudo apt install python3 nmap smbclient git curl unzip docker.io docker-compose
```

</details>

<details open>
<summary><b>Ubuntu</b> (24.04 or later)</summary>

```bash
sudo apt update
sudo apt install python3 nmap smbclient git curl unzip docker.io docker-compose-v2
```

</details>

<details open>
<summary><b>Debian</b> (13 or later)</summary>

```bash
sudo apt update
sudo apt install python3 nmap smbclient git curl unzip docker.io docker-compose
```

If it says `sudo: command not found` or that you are not in the sudoers file, see
[If something fails](docs/getting-started.md#8-if-something-fails).

</details>

**2. Install Umbral.** From here on, everything is the same on the four systems:

```bash
git clone https://github.com/alvaroblfzz/umbral.git ~/umbral
cd ~/umbral
bash install.sh
```

Run `install.sh` **without** `sudo`. It ends by checking everything, and each line should
say `[OK]`. While the repository is private, `git clone` needs your GitHub account:
[how to clone it](docs/getting-started.md#2-get-the-code).

**3. Practise.** Turn on Docker and the practice machine, and scan it:

```bash
sudo systemctl start docker
umbral lab up
umbral 172.30.99.10
```

Port 21 (FTP) must come out in red with `START HERE`. When you finish: `umbral lab down`.

**4. Use it on another machine** you have permission to test, such as one from Hack The Box:

```bash
umbral allow 10.10.10.5
umbral 10.10.10.5
```

Each step in detail, with what you should see: **[docs/getting-started.md](docs/getting-started.md)**.

## Commands

| Command | What it does |
|---|---|
| `umbral IP` | Analyses the machine (short for `umbral scan IP`) |
| `umbral show IP` | Shows the saved result again, in colour, without scanning |
| `umbral show IP --all` | The same, with every finding instead of the best one per port |
| `umbral list` | Lists the machines already analysed and where to start on each |
| `umbral allow IP` | Adds an IP to `allowed.txt`, after asking whether you have permission |
| `umbral check` | Checks that every tool is installed and says how to fix what is missing |
| `umbral lab up` / `umbral lab down` | Turns the practice machine on / off |
| `umbral --help` | The list of commands (`umbral scan --help`: the options of one) |

Options of a scan:

| Option | What it is for | Example |
|---|---|---|
| `--fast` | Only the 1000 most common ports, instead of all 65535 | `umbral 10.10.10.5 --fast` |
| `--no-nuclei` | Skips Nuclei, the slowest part | `umbral 10.10.10.5 --no-nuclei` |
| `--host NAME` | For websites that only work with their name | `umbral 10.10.10.5 --host machine.htb` |
| `--color never` | No colours (`always` forces them, for example with `less -R`) | `umbral show 10.10.10.5 --color never` |

## Reading the result

```
172.30.99.10: 5 open ports  (2026-12-30 16:54, 3 min 17 s)

PORT   LEVEL   SERVICE      WHAT WAS FOUND
21     HIGH    FTP          lets you in without a password; files: note.txt    <- START HERE
445    HIGH    SMB          you can get in without a password: public
80     HIGH    Web          has /backup (shows the list of its files), /.git/HEAD, /.git/config
22     INFO    SSH          OpenSSH 9.6p1 Ubuntu 3ubuntu13.20 Ubuntu Linux; protocol 2.0
139    INFO    SMB          Samba smbd 4.6.2

Start with port 21
  Why:  You can get in right now, with no user or password.
  Next: Log in as anonymous and look at the files.
  Try:  curl ftp://172.30.99.10:21/

What Nmap saw
  21     ftp            vsftpd 3.0.5
  22     ssh            OpenSSH 9.6p1 Ubuntu 3ubuntu13.20 Ubuntu Linux; protocol 2.0
  80     http           nginx 1.24.0 Ubuntu
  139    netbios-ssn    Samba smbd 4.6.2
  445    netbios-ssn    Samba smbd 4.6.2

Levels: HIGH  MEDIUM  LOW  INFO

Saved in /home/you/umbral/results/172.30.99.10
```

| Level | Colour | What it means | Examples |
|---|---|---|---|
| **HIGH** | red | Look at it first | FTP or SMB without a password, `/backup`, a version with a famous flaw |
| **MEDIUM** | yellow | Promising, look at it next | a medium flaw from Nuclei, a service often left without a password |
| **LOW** | cyan | Useful later | a website's home page, protected folders |
| **INFO** | grey | Only facts | the version of SSH |

The level is also written as a word, so the colours are never the only clue. The points
behind each level are my own judgement, **not** an official score such as CVSS. They are all
in one table, in [core/priority.py](core/priority.py).

Everything is saved in `results/IP/`:

| File | What is in it |
|---|---|
| `report.md` | The report: every finding, its reason, its next step and its command |
| `results.json` | The same data for programs. `umbral show` reads it |
| `raw/` | The complete output of each tool, just as it came. Open it with `less`, not `cat` |

## What it checks

```mermaid
flowchart LR
  IP(["umbral IP"]) --> P{"Is it in<br/>allowed.txt?"}
  P -- no --> X["<b>STOPPED</b><br/>nothing is sent"]
  P -- yes --> N["<b>Nmap</b><br/>open ports<br/>and versions"]
  N --> F["<b>FTP</b><br/>anonymous access"]
  N --> S["<b>SMB</b><br/>open shares"]
  N --> W["<b>Web</b><br/>home page,<br/>ffuf and Nuclei"]
  N --> O["<b>SSH and the rest</b><br/>name and version"]
  F --> R["<b>Order</b><br/>points and reason"]
  S --> R
  W --> R
  O --> R
  R --> Z(["Screen and<br/>results/IP/"])
```

| Service | What it does | Tool |
|---|---|---|
| **Every TCP port** | Which are open, the service and its version | Nmap (`-sT`, no `sudo`) |
| **FTP** | Tries to log in as `anonymous` and lists the first files | Python |
| **SMB** | Lists the shared folders and tries to open each one without a password | smbclient |
| **Web** | Title and technology of the home page | Python |
| **Web** | Hidden folders and files, from a [short list](wordlists/paths.txt) | ffuf |
| **Web** | Known flaws, only with tests that read | Nuclei |
| **SSH and the rest** | Name and version | Nmap |

### What it does not do

- It looks at **IPv4 and TCP** only. No UDP.
- **No brute force** of passwords, no exploits and no way of hiding.
- ffuf and Nuclei stay under **50 requests per second** each.
- It **does not follow redirects** to other machines: it tells you and does not visit them.
- In Nuclei it leaves out the tests that attack, bring services down, change data or use
  other servers. So it **can miss flaws that the complete Nuclei would see**.
- A Nuclei finding is a clue, not proof: confirm it by hand.

## The practice lab

A small machine with four badly configured services. It has no way out to the Internet,
and only your own computer can reach it.

```mermaid
flowchart LR
  subgraph PC["Your Linux"]
    U["<b>umbral</b>"]
    subgraph NET["Docker network 172.30.99.0/24, no Internet"]
      T["<b>umbral-target</b><br/>172.30.99.10"]
    end
  end
  U --> T
```

| Port | Service | What is wrong, on purpose |
|---|---|---|
| 21 | FTP (vsftpd) | Anyone can log in and read `note.txt` |
| 22 | SSH (OpenSSH) | Nothing: it is there so that not everything is a lead |
| 80 | Web (nginx) | `/backup` shows its files, and `/.git` was left behind |
| 139, 445 | SMB (Samba) | The `public` share opens without a password |

## Requirements

| | What you need |
|---|---|
| System | **Arch**, **Kali**, **Ubuntu** 24.04 or later, or **Debian** 13 or later, on 64-bit Intel or AMD. On Windows or macOS, inside a virtual machine with one of them |
| From `pacman` or `apt` | Python 3.11 or later, `nmap`, `smbclient`, `git`, `curl`, `unzip` |
| Only for the lab | Docker and Docker Compose 2. The package names change: Arch `docker docker-compose`, Ubuntu `docker.io docker-compose-v2`, Kali and Debian `docker.io docker-compose` |
| Installed by `install.sh` | **ffuf 2.3.0** and **Nuclei 3.11.1**, from their official GitHub releases, and the Nuclei templates |
| Python libraries | None |

`umbral check` tells you what is missing.

## How it is built

Umbral writes no scanner of its own. It runs tools that already exist, **reads their output
in a fixed format** (XML or JSON) and decides what matters.

- **Permission first** ([core/permission.py](core/permission.py)). The text becomes a real
  IP address and must be on the list. A name such as `machine.htb` is only accepted if it
  points to that same IP.
- **One place to run programs** ([core/runner.py](core/runner.py)). Always with a time
  limit, and never with `shell=True`, so a text cannot turn into a second command.
- **The machine's texts are not trusted** ([core/screen.py](core/screen.py)). A website's
  title is written by whoever controls it: control characters are removed before showing it,
  and names are quoted before they go into a suggested command.
- **Downloads are checked** ([install.sh](install.sh)). ffuf and Nuclei have a fixed version
  and SHA-256 fingerprint. If the file is not exactly that one, the install stops.
- **One failure does not stop the rest.** If a tool is missing or fails, you get a warning
  and the other checks carry on.

Every decision, explained in plain words: [docs/how-it-works.md](docs/how-it-works.md).

## How it is tested

| Layer | What it proves | Where it runs |
|---|---|---|
| **Unit tests** | An IP without permission is never accepted, each tool's output is read well, a machine's text cannot run commands or change your terminal, the colours and the saved results | [tests](.github/workflows/tests.yml), on every change |
| **Shell scripts** | `install.sh` and the others, with ShellCheck | the same |
| **Real scan on each system** | On a clean Arch, Kali, Ubuntu and Debian: installs the packages of this README and Umbral, turns on the lab, scans it with every tool and checks that every planted flaw is found | the same |

To run them yourself, in `~/umbral`:

```bash
python3 -m unittest                  # unit tests: seconds, no network
bash tests/check-lab.sh              # real scan: minutes, with the lab on
sudo bash tests/try-system.sh debian:13   # everything, on a clean copy of another system
```

## Repository layout

```
.
├── umbral.py               # the commands, and the five steps of a scan
├── install.sh              # installs ffuf, Nuclei and the "umbral" command
├── allowed.example.txt     # example of the list of IPs you may test
├── core/
│   ├── permission.py       # decides whether an IP may be touched
│   ├── runner.py           # runs the external tools, with a time limit
│   ├── priority.py         # points, reasons and order
│   ├── screen.py           # cleans texts, colours and tables
│   ├── results.py          # saves and reads results.json and report.md
│   ├── doctor.py           # umbral check
│   ├── system.py           # the install command of each Linux
│   └── lab.py              # umbral lab up / down
├── checks/                 # one file per check: nmap, ftp, smb, web, ffuf, nuclei
├── wordlists/paths.txt     # the names ffuf tries
├── lab/                    # the practice machine (Docker)
├── tests/                  # unit tests, the real scan and the test of each system
├── docs/                   # guides and images
└── .github/                # automatic tests, issue and pull request templates
```

`allowed.txt` and `results/` are created on your computer and are **never uploaded**: they
are in `.gitignore`.

## Documentation

| Document | What is in it |
|---|---|
| [docs/getting-started.md](docs/getting-started.md) | Install, practise, use it on a real target, update, troubleshooting |
| [docs/how-it-works.md](docs/how-it-works.md) | The code file by file, and why each decision was made |
| [docs/lessons-learned.md](docs/lessons-learned.md) | What broke while building it, and how it was solved |
| [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) | How to report a problem or send a change |

## Status

What has been proven, and how:

| Part | State |
|---|---|
| **Arch, Kali, Ubuntu 24.04 and Debian 13** | On a clean copy of each one, in a container: packages, `install.sh` as a normal user, and the whole lab scanned with every tool. All the planted flaws were found |
| **A real Arch Linux** | The first version, before the colours and the new commands, was installed on a virtual machine and scanned the whole lab with no errors |
| **Kali, Ubuntu and Debian on a computer or virtual machine** | Not tried yet: only in containers, where Docker is started by hand instead of with `systemctl` |
| **Hack The Box machines** | Not tried yet |

It is a small tool on purpose. [AutoRecon](https://github.com/Tib3rius/AutoRecon) does much
more; Umbral is meant to be read and understood in one sitting.

## Contributing

Something does not work? Run `umbral check`, look at
[If something fails](docs/getting-started.md#8-if-something-fails), and if that does not
help, open an issue: [CONTRIBUTING.md](CONTRIBUTING.md) says what to include.

## Authors

[Álvaro Berná](https://github.com/alvaroblfzz), with [Aleix Pascual](https://github.com/apascual-sec) as
collaborator. The documentation follows the structure of
[Tenant 0](https://github.com/apascual-sec/tenant-0-prolab), the lab they built together.

## License

[MIT](LICENSE). Nmap, ffuf, Nuclei and the other tools are not included here and keep their
own licences: see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
