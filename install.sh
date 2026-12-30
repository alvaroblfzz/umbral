#!/bin/bash
# Sets up Umbral on Arch, Kali, Ubuntu or Debian. Use: bash install.sh
# Downloads ffuf and Nuclei from their official pages and creates the "umbral" command.
set -euo pipefail

folder="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
temporary="$(mktemp -d)"
trap 'rm -rf "$temporary"' EXIT

# Fixed version and its official fingerprint (SHA-256). If the downloaded file is
# not exactly that one, the fingerprint does not match and the install stops.
FFUF_URL="https://github.com/ffuf/ffuf/releases/download/v2.3.0/ffuf_2.3.0_linux_amd64.tar.gz"
FFUF_SHA256="b2a3c725fcb9da175159682f54d6e9149f2905b00d84d155e7efc5d599975ceb"
NUCLEI_URL="https://github.com/projectdiscovery/nuclei/releases/download/v3.11.1/nuclei_3.11.1_linux_amd64.zip"
NUCLEI_SHA256="ea63d4ae232808cd7c6bc00d0142428e231fab59dae01042246097d195835ab6"

if [ "$(id -u)" -eq 0 ]; then
    echo "Run it without sudo. It asks for your password when it needs it."
    exit 1
fi
if [ "$(uname -m)" != "x86_64" ]; then
    echo "This installer only works on x86_64 computers."
    exit 1
fi

# 1. Programs that come from the system's own repositories.
missing=""
for program in python3 nmap smbclient git curl unzip tar; do
    command -v "$program" > /dev/null || missing="$missing $program"
done
if [ -n "$missing" ]; then
    echo "These programs are missing:$missing"
    # Package names are the program names, except for Python on Arch.
    if command -v pacman > /dev/null; then
        echo "Install them and run this again:  sudo pacman -S --needed${missing/python3/python}"
    elif command -v apt > /dev/null; then
        echo "Install them and run this again:  sudo apt install$missing"
    else
        echo "Install them with your package manager and run this again."
    fi
    exit 1
fi

# 2. ffuf and Nuclei, only if they are not there yet.
if command -v ffuf > /dev/null; then
    echo "[ok] ffuf was already installed"
else
    echo "[*] Downloading ffuf..."
    curl -fL --progress-bar -o "$temporary/ffuf.tar.gz" "$FFUF_URL"
    echo "$FFUF_SHA256  $temporary/ffuf.tar.gz" | sha256sum -c -
    tar -xzf "$temporary/ffuf.tar.gz" -C "$temporary" ffuf
    sudo install -m 755 "$temporary/ffuf" /usr/local/bin/ffuf
fi
if command -v nuclei > /dev/null; then
    echo "[ok] Nuclei was already installed"
else
    echo "[*] Downloading Nuclei..."
    curl -fL --progress-bar -o "$temporary/nuclei.zip" "$NUCLEI_URL"
    echo "$NUCLEI_SHA256  $temporary/nuclei.zip" | sha256sum -c -
    unzip -q "$temporary/nuclei.zip" nuclei -d "$temporary"
    sudo install -m 755 "$temporary/nuclei" /usr/local/bin/nuclei
fi

# 3. Nuclei templates: the list of flaws it knows how to look for.
if [ -d "$HOME/nuclei-templates/http" ]; then
    echo "[ok] The Nuclei templates were already there"
else
    echo "[*] Downloading the Nuclei templates..."
    git clone --quiet --depth 1 https://github.com/projectdiscovery/nuclei-templates \
        "$HOME/nuclei-templates"
fi

# 4. Your list of allowed IPs, if it does not exist yet.
if [ ! -e "$folder/allowed.txt" ]; then
    cp "$folder/allowed.example.txt" "$folder/allowed.txt"
    echo "[ok] Created allowed.txt, with only the lab's IP"
fi

# 5. The "umbral" command, so you do not have to type python3 and the whole path.
printf '#!/bin/bash\nexec python3 %q "$@"\n' "$folder/umbral.py" > "$temporary/umbral"
sudo install -m 755 "$temporary/umbral" /usr/local/bin/umbral
echo
python3 "$folder/umbral.py" check
echo
echo "Done. Try: umbral --help"
