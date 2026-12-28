"""What does this machine allow? Prints one line for each thing that some labs need."""
import platform
import shutil
import subprocess

CHECKS = [
    ("system", "grep PRETTY_NAME /etc/os-release | cut -d= -f2; uname -r; nproc; free -g | awk '/Mem/{print $2 \" GB\"}'"),
    ("user", "whoami"),
    ("tools", "for t in uv gcc make gdb valgrind sudo docker tmux nvcc; do command -v $t || echo no $t; done"),
    ("apt", "apt-get -qq update && apt-get -qq install -y iproute2 iputils-ping tcpdump valgrind gdb strace tmux > /dev/null && echo installed"),
    ("strace and gdb", "strace -c true 2>&1 | tail -1; gdb -q -batch -ex run -ex bt --args true 2>&1 | tail -2"),
    ("valgrind", "valgrind true 2>&1 | tail -1"),
    ("network namespace", "ip netns add probe && ip netns exec probe ip link set lo up && ip netns del probe && echo works"),
    ("virtual cable", "ip link add pa type veth peer name pb && ip link del pa && echo works"),
    ("capture packets", "timeout 3 tcpdump -c 1 -i lo & sleep 1; ping -c 2 127.0.0.1 > /dev/null; wait; echo end"),
    ("perf and huge pages", "cat /proc/sys/kernel/perf_event_paranoid /sys/kernel/mm/transparent_hugepage/enabled"),
    ("docker", "apt-get -qq install -y docker.io > /dev/null; (dockerd > /tmp/dockerd.log 2>&1 &); sleep 12; docker run --rm hello-world 2>&1 | head -5; tail -3 /tmp/dockerd.log"),
    ("docker, no network rules", "pkill dockerd; sleep 2; (dockerd --iptables=false --bridge=none --storage-driver=vfs > /tmp/dockerd2.log 2>&1 &); sleep 12; docker run --rm --network=host hello-world 2>&1 | head -5; tail -3 /tmp/dockerd2.log"),
]
print("python:", platform.python_version(), shutil.which("python3"))
for name, command in CHECKS:
    try:
        r = subprocess.run(["bash", "-c", command], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=240)
        print(f"{name}: [{r.returncode}] " + r.stdout.strip()[-600:].replace("\n", "\n    "), flush=True)
    except subprocess.TimeoutExpired:
        print(f"{name}: took too long", flush=True)
