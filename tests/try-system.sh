#!/bin/bash
# Follows the README inside a clean copy of another Linux: packages, installer, lab and scan.
# Use: bash tests/try-system.sh IMAGE, for example kalilinux/kali-rolling. Needs Docker.
set -euo pipefail

folder="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# --privileged lets this container run its own Docker, as a real computer would.
docker run --rm --privileged -v /var/lib/docker -v "$folder:/source:ro" "$1" bash -euc '
    . /etc/os-release
    echo "== $PRETTY_NAME"
    tools="nmap smbclient git curl unzip"
    case "$ID" in
        arch)   pacman -Syu --noconfirm --needed sudo python $tools docker docker-compose ;;
        ubuntu) apt-get update; apt-get install -y sudo python3 $tools docker.io docker-compose-v2 ;;
        *)      apt-get update; apt-get install -y sudo python3 $tools docker.io docker-compose ;;
    esac

    useradd -m tester
    echo "tester ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/tester
    cp -r /source /home/tester/umbral
    rm -rf /home/tester/umbral/results /home/tester/umbral/allowed.txt
    chown -R tester /home/tester/umbral

    # A container has no systemctl, so Docker is started by hand.
    dockerd > /tmp/dockerd.log 2>&1 &
    timeout 60 bash -c "until docker info > /dev/null 2>&1; do sleep 1; done" \
        || { cat /tmp/dockerd.log; exit 1; }

    sudo -iu tester bash -euc "cd ~/umbral; bash install.sh; umbral lab up; bash tests/check-lab.sh; umbral lab down"
'
