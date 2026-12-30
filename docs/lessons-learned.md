# Lessons learned

Real problems that came up while building Umbral, and how they were solved.

## The practice machine died between one scan and the next

**What happened.** The first scan went well. In the second one, the machine was off.

**Why.** In Docker, the first process of a container has an extra job: collecting the
processes that finish. That process was `vsftpd`, which is not made for it, and it closed.

**The fix.** `init: true` in [lab/compose.yaml](../lab/compose.yaml). It puts a tiny process in
front, whose only job is that one.

## A `.git` folder cannot be stored inside a repository

**What happened.** The lab's website needs a forgotten `/.git`, but Git refuses to save a folder
with that name.

**The fix.** The [Dockerfile](../lab/Dockerfile) creates it while the machine is being built.

## Files edited on Windows fail on Linux

**Why.** Windows ends each line with two characters (CRLF) and Linux with one (LF). Bash does
not understand the extra one.

**The fix.** [.gitattributes](../.gitattributes) makes Git use LF always. Also, Notepad can add
a hidden mark at the start of a file, so `allowed.txt` is read in a way that ignores it.

## Some Nuclei templates talk to other servers

**What happened.** Some templates carry a fixed address, for example to try a key on GitHub.
That would send traffic to a machine that is not on the list.

**The fix.** Umbral reads the templates before using them and drops those. There is a test that
checks it.
