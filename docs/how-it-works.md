# How it works

The code file by file, and the reason behind each decision.

## The path of a scan

1. **[umbral.py](../umbral.py)** is the director. It reads the command and calls the others in
   order. If a port fails, it writes a warning and goes on with the next one.
2. **[core/permission.py](../core/permission.py)** turns the text into a real IP address and
   looks for it in `allowed.txt`. If anything is wrong, it stops before sending anything.
3. **[checks/nmap.py](../checks/nmap.py)** runs Nmap twice: first it finds the open ports, and
   then it asks only those for their version. That is faster than asking all 65535.
4. **[checks/ftp.py](../checks/ftp.py)**, **[smb.py](../checks/smb.py)** and
   **[web.py](../checks/web.py)** check each service. The web one also uses
   **[ffuf.py](../checks/ffuf.py)** and **[nuclei.py](../checks/nuclei.py)**. Each one returns
   a list of *findings*.
5. **[core/priority.py](../core/priority.py)** has a table with the points, the reason and the
   next step of each kind of finding. Ordering them is just comparing those points.
6. **[core/results.py](../core/results.py)** saves the result, and
   **[core/screen.py](../core/screen.py)** paints it.

Every external program is started from [core/runner.py](../core/runner.py), except Docker,
which only `umbral lab` uses.

## What a finding is

A small piece of data with five things: the port, the service, the **rule** that applies, the
text, and the command to look at it by hand. For example:

```python
Finding(21, "FTP", "ftp_anonymous", "lets you in without a password", "curl ftp://10.10.10.5:21/")
```

`ftp_anonymous` is a row of the table in `priority.py`: 85 points, *"You can get in right now,
with no user or password"*. To change the order of the results you only change that table.

## Decisions

### Why a list of allowed IPs?

A typing mistake in an IP can mean scanning someone else's machine. With the list, a mistake
stops the program instead.

### Why not `shell=True`?

With `shell=True`, a text such as `10.10.10.5; rm -rf ~` could run a second command. Umbral
passes a list of words, so that text is never read as a command.

### Why are the texts cleaned?

The title of a website is written by the machine being analysed. It could carry codes that wipe
the terminal or hide text. Control characters are removed before anything is shown or saved
as a finding.

The suggested commands have the same problem: a shared folder could be called `x; rm -rf ~`,
and you are going to paste that command. `shlex.quote` puts it in quotes, so the terminal
reads it as a name and nothing else.

### Why does Nmap use `-sT` and `-Pn`?

`-sT` opens normal connections, as a browser does. It is slower and noisier than `-sS`, but
needs no administrator rights. `-Pn` skips the ping, because many machines do not answer it and
Nmap would think they are off.

### How does it avoid touching another machine?

- The IP must be on the list, and a name such as `machine.htb` must point to that IP.
- It follows no redirects: if a website sends you elsewhere, it only tells you.
- In Nuclei, `-ni` turns off the external servers, and the templates that carry another
  server's address are left out.

### Which Nuclei tests are left out, and how?

Two filters, in [checks/nuclei.py](../checks/nuclei.py):

1. **By label:** the ones marked as denial of service, brute force, code execution, injection
   and similar.
2. **By content:** Umbral reads each template and drops the ones that send `POST`, `PUT`,
   `PATCH` or `DELETE`, because they could change data.

The price is that it can miss real flaws. It is a trade: less seen, less risk.

### What does `-ac` do in ffuf?

First it tries some made-up paths, to learn what the error page looks like. Then it drops the
answers that are the same.

### Is trying folder names brute force?

It is a short list of common names, at a limited speed. No passwords are tried.

### Why Python with no libraries?

There is less to install, less to break and less code from others to trust. Python already
brings what is needed: XML, JSON, FTP and HTTP.

### Who decides the points?

I do. They follow one idea: what gives access sooner goes first. Getting in without a password
is worth more than knowing a version. It is not an official score such as CVSS.

## Three exercises to check you understand it

1. Change the points of `web_sensitive` in `core/priority.py` so that the website beats FTP.
   What is marked as `START HERE` now?
2. Add a name to `wordlists/paths.txt` and create that page in `lab/web/`. Run `umbral lab up`
   again and scan. Does it find it?
3. Delete the IP from `allowed.txt` and scan. Which line of the code stopped it?
