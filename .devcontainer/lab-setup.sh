#!/usr/bin/env bash
# Prepare the lab workspace of one course. devcontainer.json says what the course needs.
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
export DEBIAN_FRONTEND=noninteractive

manual=
case " ${LAB_APT:-} " in *" man-db "*) manual=1 ;; esac
if [ -n "$manual" ]; then
    # The image leaves out the manual pages. Computing Tools for AI and Programming in C need them.
    sudo rm -f /etc/dpkg/dpkg.cfg.d/excludes
    if [ "$(dpkg-divert --truename /usr/bin/man)" = /usr/bin/man.REAL ]; then
        sudo rm -f /usr/bin/man
        sudo dpkg-divert --quiet --remove --rename /usr/bin/man
    fi
fi
sudo apt-get update
# shellcheck disable=SC2086
sudo -E apt-get install -y --no-install-recommends python3 python3-venv python3-pip python3-dev git make curl ca-certificates ${LAB_APT:-}
if [ -n "$manual" ]; then
    sudo -E apt-get install -y --reinstall --no-install-recommends bash coreutils diffutils findutils git-man grep gzip less \
        man-db mawk nano openssh-client openssl procps sed tar tmux tree util-linux vim-common
fi
if [ -n "${LAB_POSTGRES:-}" ]; then
    sudo -E apt-get install -y --no-install-recommends postgresql-common
    echo 'create_main_cluster = false' | sudo tee -a /etc/postgresql-common/createcluster.conf > /dev/null
    sudo /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y
    sudo -E apt-get install -y --no-install-recommends postgresql-18 postgresql-18-pgvector
fi
sudo rm -rf /var/lib/apt/lists/*
[ -z "${LAB_ONLY_APT:-}" ] || exit 0

python3 -m venv ~/.venv
# shellcheck disable=SC1090
. ~/.venv/bin/activate
pip install --quiet --upgrade pip ipykernel
# shellcheck disable=SC2086
[ -z "${LAB_PIP:-}" ] || pip install --quiet ${LAB_PIP}
for folder in ${LAB_FOLDERS:-}; do
    # The lab sheets use ~/<folder>
    ln -sfn "$repo/labs/$folder" ~/"$folder"
    if [ -n "${LAB_EDITABLE:-}" ]; then
        pip install --quiet -e "$repo/labs/$folder[dev]"
    elif [ -f "$repo/labs/$folder/requirements.txt" ]; then
        # The CPU build of PyTorch is enough for every lab, and it is much smaller
        pip install --quiet --extra-index-url https://download.pytorch.org/whl/cpu -r "$repo/labs/$folder/requirements.txt"
    fi
    # Computing Tools for AI: the data of the course, and the folder ~/course that Session 1 makes
    if [ -f "$repo/labs/$folder/course-data.zip" ]; then
        cp "$repo/labs/$folder/course-data.zip" ~/course-data.zip
        if [ -n "${LAB_COURSE_FOLDER:-}" ]; then
            mkdir -p ~/course
            unzip -q ~/course-data.zip -d ~/course
            mv ~/course/course-data ~/course/data
        fi
    fi
done
if [ -n "${LAB_RARS:-}" ]; then
    curl -sSfL -o ~/rars.jar https://github.com/TheThirdOne/rars/releases/download/v1.6/rars1_6.jar
fi
if [ -n "${LAB_PREPARE:-}" ]; then
    (cd "$repo/$LAB_DIR" && bash -c "$LAB_PREPARE")
fi
echo "The lab workspace is ready. Open the lab sheet in Jnanova and start with the first task."
