#!/usr/bin/env bash
# Runs each time the workspace starts. From then on the work is saved every two minutes.
# Smaller network packets, also for the containers: some networks lose the large ones.
sudo ip link set eth0 mtu 1400
sudo iptables -t mangle -C FORWARD -p tcp --tcp-flags SYN,RST SYN -j TCPMSS --clamp-mss-to-pmtu 2> /dev/null ||
    sudo iptables -t mangle -A FORWARD -p tcp --tcp-flags SYN,RST SYN -j TCPMSS --clamp-mss-to-pmtu
pkill -f "lab keep-saving" || true
nohup setsid lab keep-saving > /dev/null 2>&1 &
sleep 1
