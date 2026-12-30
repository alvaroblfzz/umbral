# Contributing to Umbral

Thanks for trying it. This page says how to report a problem and how to check a change.

## Before anything else: no real targets

Never paste the IP, the name or the results of a machine that is not yours, and never upload
`allowed.txt` or `results/`. For an example, use the practice lab.

## Something does not work

```bash
umbral check       # is everything installed?
umbral lab up      # does it also fail with the practice machine?
umbral 172.30.99.10
```

If [If something fails](docs/getting-started.md#8-if-something-fails) does not solve it, open an
issue with:

- your distribution and the output of `python3 --version`;
- the command you typed and everything it printed;
- the output of `umbral check`.

## Changing something

| What | Where |
|---|---|
| The points, the reasons and the order | `core/priority.py` |
| A new check for a service | A new file in `checks/`, called from `run_checks` in `umbral.py` |
| The colours and the tables | `core/screen.py` |
| The folders ffuf tries | `wordlists/paths.txt` |
| The practice machine | `lab/` |

Rules that do not change:

- Nothing is sent to an IP that is not in `allowed.txt`.
- Umbral looks, but does not attack: no exploits, no brute force, no hiding.
- External tools are started with `core/runner.py`, never with `shell=True`.
- Every text that comes from the machine goes through `clean()`.
- No Python libraries, and code short enough to be explained.

## Check your change

In the project folder:

```bash
python3 -m unittest             # unit tests
bash tests/check-lab.sh         # real scan, with the lab on
sudo bash tests/try-system.sh kalilinux/kali-rolling   # everything, on a clean Kali
```

A fix comes with a test that fails without it. One topic per pull request.
