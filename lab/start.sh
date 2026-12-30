#!/bin/bash
# Starts the four services. The last one keeps the container alive.
/usr/sbin/sshd
nginx
smbd --daemon
exec vsftpd /etc/vsftpd.conf
