# Third-party notices

Umbral is released under the [MIT License](LICENSE). It includes no code from other projects:
it runs programs that are installed on your computer, each one under its own terms.

| Program | What Umbral uses it for | Project |
|---|---|---|
| Nmap | Open ports and versions | https://nmap.org |
| ffuf | Folders of a website | https://github.com/ffuf/ffuf |
| Nuclei | Known flaws in websites | https://github.com/projectdiscovery/nuclei |
| Nuclei templates | The list of flaws | https://github.com/projectdiscovery/nuclei-templates |
| smbclient (Samba) | Shared folders | https://www.samba.org |
| curl | Downloads and suggested commands | https://curl.se |
| Docker | The practice machine | https://www.docker.com |

The practice machine is built on your computer from the official Ubuntu image, with the vsftpd,
OpenSSH, nginx and Samba packages from Ubuntu.
