import os, subprocess, sys, time

cmds = sys.argv[1:]
proc = subprocess.Popen(["make", "-s", "qemu", "CPUS=3"], stdin=subprocess.PIPE,
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
os.set_blocking(proc.stdout.fileno(), False)
buf = b""

def wait_for(pat, timeout):
    global buf
    end = time.time() + timeout
    while time.time() < end:
        try:
            chunk = proc.stdout.read()
        except BlockingIOError:
            chunk = None
        if chunk:
            sys.stdout.write(chunk.decode(errors="replace"))
            sys.stdout.flush()
            buf += chunk
            if pat in buf:
                buf = buf[buf.index(pat) + len(pat):]
                return True
        else:
            time.sleep(0.1)
    return False

ok = wait_for(b"$ ", 60)
for c in cmds:
    if not ok:
        break
    proc.stdin.write((c + "\n").encode())
    proc.stdin.flush()
    ok = wait_for(b"\n$ ", 1500)
proc.stdin.write(b"\x01x")
proc.stdin.flush()
time.sleep(1)
proc.kill()
print("\n[runner] finished, ok =", ok)
