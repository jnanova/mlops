#!/usr/bin/env bash
# Start the server "aiserver" that Computing Tools for AI logs in to with ssh. It runs inside this workspace, and only this
# workspace can reach it. The login, the password and the fingerprint are in ~/aiserver-slip.txt.
set -euo pipefail
login=s27ai014
slip=~/aiserver-slip.txt
python=${LAB_PYTHON:-$HOME/.venv/bin}
grep -q ' aiserver$' /etc/hosts || echo "127.0.0.2 aiserver" | sudo tee -a /etc/hosts > /dev/null
if ! id "$login" > /dev/null 2>&1; then
    # A server that the student had on another day keeps its password and its key
    password=$(awk '/^Password/ {print $2}' "$slip" 2> /dev/null || true)
    password=${password:-$(openssl rand -hex 4)}
    sudo useradd --create-home --shell /bin/bash "$login" 2> /dev/null
    sudo chown -R "$login:$login" "/home/$login"
    echo "$login:$password" | sudo chpasswd
    sudo mkdir -p /etc/ssh/aiserver
    sudo test -f /etc/ssh/aiserver/host_key || sudo ssh-keygen -q -t ed25519 -N "" -C aiserver -f /etc/ssh/aiserver/host_key
    {
        echo "Server:       aiserver"
        echo "Login:        $login"
        echo "Password:     $password"
        echo "Fingerprint:  $(sudo ssh-keygen -lf /etc/ssh/aiserver/host_key.pub | awk '{print $2}')"
    } > "$slip"
fi
[ -n "${LAB_PYTHON:-}" ] || chmod o+x ~  # so that the login of the server can use the same Python
pid=$(sudo cat /run/sshd/aiserver.pid 2> /dev/null || true)
if [ -z "$pid" ] || ! grep -q sshd "/proc/$pid/comm" 2> /dev/null; then
    sudo mkdir -p /run/sshd
    names=/usr/local/lib/aiserver
    start="exec /usr/sbin/sshd -o ListenAddress=127.0.0.2 -o Port=22 -o HostKey=/etc/ssh/aiserver/host_key \
        -o PasswordAuthentication=yes -o PidFile=/run/sshd/aiserver.pid"
    path=$python:/usr/local/bin:/usr/bin:/bin
    if sudo unshare --uts true 2> /dev/null; then
        # Its own UTS namespace gives the server its own host name
        sudo unshare --uts bash -c "hostname aiserver && $start -o 'SetEnv=PATH=$path'"
    else
        # Google Colab does not allow that. There the prompt and the command hostname give the name of the server
        sudo mkdir -p "$names"
        printf '#!/bin/sh\necho aiserver\n' | sudo tee "$names/hostname" > /dev/null
        sudo chmod 755 "$names/hostname"
        sudo sed -i 's/\\h/aiserver/g' "/home/$login/.bashrc"
        sudo bash -c "$start -o 'SetEnv=PATH=$names:$path'"
    fi
fi
