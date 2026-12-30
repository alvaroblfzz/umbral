# Getting started: install Umbral, practise and use it

This guide goes from a clean Linux (Arch, Kali, Ubuntu or Debian) to your first real scan. You need no previous
experience: every step says **what to type, where, and what you should see**.

> ⚠️ Use Umbral only on machines you own or have written permission to test.

**Time:** about 10 minutes, plus the downloads.

---

## Contents

1. [What you are going to set up](#1-what-you-are-going-to-set-up)
2. [Get the code](#2-get-the-code)
3. [Install](#3-install)
4. [First scan: the practice machine](#4-first-scan-the-practice-machine)
5. [Scan a real target](#5-scan-a-real-target)
6. [Look at the results](#6-look-at-the-results)
7. [Update, move and uninstall](#7-update-move-and-uninstall)
8. [If something fails](#8-if-something-fails)
9. [Questions](#9-questions)

---

## 1. What you are going to set up

| Piece | What it is for | Where it comes from |
|---|---|---|
| **Umbral** | Runs the others and tells you where to start | this repository |
| **Nmap** | Finds the open ports and the version of each service | your system |
| **smbclient** | Talks to Windows shared folders (SMB) | your system |
| **ffuf** | Finds folders of a website that are not in sight | `install.sh` |
| **Nuclei** | Looks for known flaws in websites | `install.sh` |
| **Docker** | Runs the practice machine | your system |

"Your system" means its own package manager: `pacman` on Arch, `apt` on Kali, Ubuntu and
Debian.

Everything runs on Linux. If your computer has Windows, use a virtual machine with one of the
four: all the commands in this guide go **inside it**.

---

## 2. Get the code

If `git` is missing, install it first: `sudo pacman -S --needed git` on Arch, or
`sudo apt update` and `sudo apt install git` on the others.

### If the repository is public

In any folder:

```bash
git clone https://github.com/alvaroblfzz/umbral.git ~/umbral
```

### If the repository is private

GitHub does not accept your account password in the terminal. The simplest way is an SSH
key: a pair of files that prove it is you.

1. Create the key. Press Enter to accept the folder, and choose a passphrase:

   ```bash
   ssh-keygen -t ed25519
   ```

   If it says `ssh-keygen: command not found`, install it with
   `sudo pacman -S --needed openssh` (Arch) or `sudo apt install openssh-client` (the others).
   If it asks whether to overwrite a key, answer `n`: you already have one, so use it.

2. Show the **public** half, the one ending in `.pub`, and copy the whole line:

   ```bash
   cat ~/.ssh/id_ed25519.pub
   ```

3. On GitHub, open [Settings → SSH and GPG keys → New SSH key](https://github.com/settings/ssh/new),
   paste the line and save. Never share the other file, the one without `.pub`.

4. Clone the repository. The first time it asks whether you trust `github.com`: compare the
   fingerprint with [the official ones](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints)
   and type `yes`.

   ```bash
   git clone git@github.com:alvaroblfzz/umbral.git ~/umbral
   ```

### Without git

On GitHub, **Code → Download ZIP**. Unzip it so that `umbral.py` ends up directly inside
`~/umbral`.

### Check it

```bash
ls ~/umbral
```

You should see `umbral.py`, `install.sh` and `lab`, among others.

---

## 3. Install

**Step 1.** Install the programs it needs, with the block for your system. Those you already
have are skipped.

**Arch Linux**

```bash
sudo pacman -S --needed python nmap smbclient git curl unzip docker docker-compose
```

> **404 error?** Your package list is old, and the whole system has to be updated with
> `sudo pacman -Syu`. On a virtual machine, take a snapshot first. Never use
> `pacman -Sy package`: it leaves the system half updated.

**Kali Linux**

```bash
sudo apt update
sudo apt install python3 nmap smbclient git curl unzip docker.io docker-compose
```

Kali may already bring Nmap, ffuf and others. The Docker package is `docker.io`: the one called
`docker` is a different program.

**Ubuntu** (24.04 or later)

```bash
sudo apt update
sudo apt install python3 nmap smbclient git curl unzip docker.io docker-compose-v2
```

**Debian** (13 or later)

```bash
sudo apt update
sudo apt install python3 nmap smbclient git curl unzip docker.io docker-compose
```

> **`sudo` does not work?** Debian does not set it up if you chose a password for `root` when
> installing. Type `su -` and the `root` password, then `apt install sudo` and
> `usermod -aG sudo YOUR-USER`. Log out and in again.

**Already have Docker from docker.com?** Leave `docker.io` and the Compose package out of the
command: yours is enough, and the two get in each other's way.

**Step 2.** Install Umbral. Go into its folder and run the installer, **without** `sudo`:

```bash
cd ~/umbral
bash install.sh
```

It asks for your password (nothing shows while you type it, that is normal) and:

1. downloads ffuf and Nuclei from their official pages and checks their fingerprint;
2. downloads the Nuclei templates into `~/nuclei-templates` (this can take a while);
3. creates `allowed.txt`, with only the practice machine in it;
4. creates the `umbral` command in `/usr/local/bin`.

What is already installed is skipped, so you can run it again safely.

**Step 3.** The installer ends with this check. You can repeat it whenever you want with
`umbral check`:

```
[OK] nmap
[OK] smbclient
[OK] ffuf
[OK] nuclei
[OK] Nuclei templates
[OK] allowed.txt (1 IPs)

Everything is ready.
```

If a line says `[X]`, the arrow under it says how to fix it.

---

## 4. First scan: the practice machine

It works from any folder.

**Step 1.** Turn on Docker. If nothing is printed, it went well:

```bash
sudo systemctl start docker
```

**Step 2.** Turn on the practice machine. The first time it takes a few minutes, because it
has to be downloaded and built:

```bash
umbral lab up
```

It ends with `The practice machine is on`.

**Step 3.** Scan it. It takes about three minutes, almost all of them for Nuclei:

```bash
umbral 172.30.99.10
```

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

**Step 4.** Do what it says. Copy the command after `Try:` and run it:

```bash
curl ftp://172.30.99.10:21/
```

It lists `note.txt`. Read it by adding its name:

```bash
curl ftp://172.30.99.10:21/note.txt
```

The note mentions the website's `/backup` folder, which Umbral found too. That is how one
clue leads to the next.

**Step 5.** When you finish, turn it off:

```bash
umbral lab down
```

---

## 5. Scan a real target

For example, a Hack The Box machine.

**Step 1.** Connect to the lab's network. On Hack The Box, download your VPN file and leave
this running in another terminal (if it is missing: `sudo pacman -S --needed openvpn` on
Arch, `sudo apt install openvpn` on the others):

```bash
sudo openvpn your-file.ovpn
```

**Step 2.** Allow the IP. It asks whether you have permission, and you have to type `yes`:

```bash
umbral allow 10.10.10.5
```

You can also edit `~/umbral/allowed.txt` by hand: one IP per line.

**Step 3.** Scan it:

```bash
umbral 10.10.10.5
```

In a hurry? Start with the common ports and no Nuclei, and do the complete scan later:

```bash
umbral 10.10.10.5 --fast --no-nuclei
```

### If the website only works with its name

Many machines send you to a name such as `machine.htb`. Umbral says `sends you to
machine.htb, which was not visited`. Then:

1. Tell your computer which IP that name has:

   ```bash
   echo "10.10.10.5 machine.htb" | sudo tee -a /etc/hosts
   ```

2. Scan again with the name:

   ```bash
   umbral 10.10.10.5 --host machine.htb
   ```

Umbral checks that the name points to the allowed IP. If not, it stops.

---

## 6. Look at the results

| You want to | Type |
|---|---|
| See the result again, in colour, without scanning | `umbral show 10.10.10.5` |
| See every finding, not only the best per port | `umbral show 10.10.10.5 --all` |
| See it page by page, keeping the colours | `umbral show 10.10.10.5 --all --color always \| less -R` |
| Know which machines you have analysed | `umbral list` |
| Read the report | `less ~/umbral/results/10.10.10.5/report.md` |
| See what a tool really said | `less ~/umbral/results/10.10.10.5/raw/nmap-versions.txt` |

You leave `less` with the `q` key.

What each level means is in the [README](../README.md#reading-the-result).

- Scanning a machine again **replaces** its previous result. To keep the old one, copy its
  folder first: `cp -r ~/umbral/results/10.10.10.5 ~/copy-10.10.10.5`
- The files in `raw/` are not cleaned. Open them with `less`: `cat` would let a hostile
  machine send codes to your terminal.

---

## 7. Update, move and uninstall

**Update** (if you used `git clone`):

```bash
cd ~/umbral
git pull
```

**Update the Nuclei templates**, to look for newer flaws:

```bash
git -C ~/nuclei-templates pull
```

**Move the folder.** The `umbral` command remembers where the folder was, so run
`bash install.sh` again from the new place.

**Uninstall.** Your results are inside `~/umbral`: copy what you want to keep before the last
command, because it cannot be undone.

```bash
umbral lab down
sudo rm /usr/local/bin/umbral
rm -rf ~/umbral
```

ffuf and Nuclei stay in `/usr/local/bin`, and the templates in `~/nuclei-templates`.

---

## 8. If something fails

Run `umbral check` first: it finds most problems.

| What you see | Why | How to fix it |
|---|---|---|
| `umbral: command not found` | The installer did not finish | `cd ~/umbral`, then `bash install.sh` |
| `can't open file '.../umbral.py'` | You moved the folder | Run `bash install.sh` from the new place |
| `STOPPED: ... is not in allowed.txt` | It is the safety check | If you have permission: `umbral allow IP` |
| `STOPPED: there are no open ports` | The machine is off, or you cannot reach it | Check that it is on and that the VPN is connected |
| `STOPPED: ... does not point to ...` | The name is not in `/etc/hosts` | [Add it](#if-the-website-only-works-with-its-name) |
| `WARNING: Web 80: ffuf is missing` | A tool is not installed. The rest of the result is valid | `bash install.sh` |
| `WARNING: ... took more than ... seconds` | The machine answers slowly | Repeat it, or use `--no-nuclei` |
| `Docker failed` | Docker is off | `sudo systemctl start docker` |
| `Pool overlaps with other one on this address space` | Another Docker network uses the same addresses | `sudo docker network ls` shows them. Turn off the project it belongs to |
| `FAILED` after `sha256sum` | The download is damaged or is not the official one | Run `bash install.sh` again. If it repeats, do not install it: open an issue |
| Error 404 in `pacman` | Your package list is old | [See the note for Arch](#3-install) |
| `Unable to locate package` in `apt` | The package list is empty or old, or your system is older than the supported ones | `sudo apt update` and try again |
| `sudo: command not found`, or `is not in the sudoers file` | Debian without `sudo` set up | [See the note for Debian](#3-install) |
| `Docker or Docker Compose is missing` | The lab needs both | Run the command it shows |
| There are no colours | The output is not a terminal, or `NO_COLOR` is set | Add `--color always` |

---

## 9. Questions

**Does it need `sudo`?** Scanning does not. Only installing and using Docker do.

**Can the target notice it?** Yes. Umbral does not hide: it opens normal connections and
leaves traces in the logs.

**Can it break something?** It is designed not to: it only reads, has a speed limit and
leaves out the dangerous Nuclei tests. But no scan is free of risk on a fragile machine, so
get permission first.

**Why did it miss something?** It looks at no UDP ports, its list of folders is short and
many Nuclei tests are left out on purpose. It tells you where to **start**, not everything
there is.

**Can I add my own folder names?** Yes: one per line in `wordlists/paths.txt`.
