#!/usr/bin/env bash
# Start the server "aiserver" that Computing Tools for AI logs in to with ssh. It runs inside this workspace, and only this
# workspace can reach it. The login, the password and the fingerprint are in ~/aiserver-slip.txt.
set -euo pipefail
login=s27ai014
grep -q ' aiserver$' /etc/hosts || echo "127.0.0.2 aiserver" | sudo tee -a /etc/hosts > /dev/null
if ! id "$login" > /dev/null 2>&1; then
    password=$(openssl rand -hex 4)
    sudo useradd --create-home --shell /bin/bash "$login"
    echo "$login:$password" | sudo chpasswd
    sudo mkdir -p /etc/ssh/aiserver
    sudo ssh-keygen -q -t ed25519 -N "" -C aiserver -f /etc/ssh/aiserver/host_key
    sudo su - "$login" -c "git config --global init.defaultBranch main"
    {
        echo "Server:       aiserver"
        echo "Login:        $login"
        echo "Password:     $password"
        echo "Fingerprint:  $(sudo ssh-keygen -lf /etc/ssh/aiserver/host_key.pub | awk '{print $2}')"
    } > ~/aiserver-slip.txt
fi
chmod o+x ~  # so that the login of the server can use the same Python
pid=$(sudo cat /run/sshd/aiserver.pid 2> /dev/null || true)
if [ -z "$pid" ] || ! grep -q sshd "/proc/$pid/comm" 2> /dev/null; then
    sudo mkdir -p /run/sshd
    # Its own UTS namespace gives the server its own host name
    sudo unshare --uts bash -c "hostname aiserver && exec /usr/sbin/sshd -o ListenAddress=127.0.0.2 -o Port=22 \
        -o HostKey=/etc/ssh/aiserver/host_key -o PasswordAuthentication=yes -o PidFile=/run/sshd/aiserver.pid \
        -o 'SetEnv=PATH=$HOME/.venv/bin:/usr/local/bin:/usr/bin:/bin'"
fi
