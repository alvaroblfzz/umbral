# Security

## The lab is vulnerable on purpose

The weaknesses of the machine in `lab/` are its content, not security bugs. Its made-up user
and password are not used anywhere else.

## What does count as a security issue

- Umbral sends something to a machine that is not in `allowed.txt`.
- A text from the analysed machine manages to run a command, change your terminal or write
  outside `results/`.
- One of its checks changes data on the machine or brings a service down.
- The practice machine can be reached from outside your computer.
- The installer accepts a file that is not the official one.

## How to report one

Use GitHub's private reporting if this repository offers it (**Security** tab → **Report a
vulnerability**). If it does not, open an issue that says only that you have a security report,
with no details, and I will get in touch.

## Using it well

Scanning a machine without permission can be a crime. Use Umbral only on machines you own,
practice labs or audits with written permission.
