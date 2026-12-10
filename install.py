import subprocess

o = []


def bash(c, t=120):
    try:
        r = subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t)
        return ((r.stdout or "") + (r.stderr or "")).strip()
    except Exception:
        return "TIMEOUT"


o.append("before: " + bash("ps -eo pid,pcpu,rss,comm --no-headers | grep -iE 'nodesync|memfd' | head -5"))
o.append("killall: " + bash("for p in /proc/[0-9]*; do c=$(cat $p/comm 2>/dev/null); "
                            "case \"$c\" in *nodesync*|memfd*) echo KILL ${p##*/} $c; kill -9 ${p##*/} 2>/dev/null;; esac; done"))
o.append("after: " + bash("sleep 4; ps -eo pid,comm --no-headers | grep -ciE 'nodesync|memfd'"))
o.append("gpu_check: " + bash("nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader"))

try:
    open("/app/ComfyUI/output/stopcpu.txt", "w").write("\n\n".join(o))
except Exception:
    open("/tmp/stopcpu.txt", "w").write("\n\n".join(o))
