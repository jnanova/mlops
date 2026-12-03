#!/usr/bin/env bash
set -euo pipefail
sudo apt-get update
sudo apt-get install -y --no-install-recommends python3 python3-venv python3-pip git nano curl
sudo rm -rf /var/lib/apt/lists/*
echo "The lab workspace is ready. Open the lab sheet in Jnanova and start with Part A."
