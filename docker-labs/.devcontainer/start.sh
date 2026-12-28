#!/usr/bin/env bash
# Runs each time the workspace starts: it saves the work every two minutes.
sudo ip link set eth0 mtu 1400
pkill -f "lab keep-saving" || true
nohup setsid lab keep-saving > /dev/null 2>&1 &
sleep 1
