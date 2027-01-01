# A program that has ended stays in /proc until somebody waits for it: with one thread, its exit code and no memory. Programs watch for exactly that.
import os, re, signal, threading, time


def read(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError as e:
        return "E%d" % e.errno


def stat(pid):
    s = read("/proc/%d/stat" % pid)
    return s.rsplit(") ", 1)[1].split() if ") " in s else [s]


def until(f):
    end = time.monotonic() + 30
    while not f() and time.monotonic() < end:
        time.sleep(0.002)


def fields(pid):
    f = stat(pid)
    if len(f) < 40:
        return f
    # state, tty, threads, size, pages, limit of pages, start of code and stack, exit signal, exit code
    keep = {"state": 0, "tpgid": 5, "minflt+": 7, "nice": 16, "threads": 17, "itreal": 18, "vsize": 20, "rss": 21,
            "code": 23, "stack": 25, "esp": 26, "eip": 27, "wchan": 32, "exitsig": 35, "exitcode": 49}
    return " ".join("%s=%s" % (k, ("some" if int(f[i]) else "0") if k in ("minflt+", "code", "stack", "vsize", "rss") else f[i]) for k, i in keep.items())


def status(pid):
    out = []
    for l in read("/proc/%d/status" % pid).splitlines():
        k = l.split(":")[0]
        v = l.split(":", 1)[1].split()
        if k in ("State", "Threads", "FDSize", "SigPnd"):
            out.append(k + "=" + " ".join(v))
        elif k in ("Umask", "VmPeak", "VmSize", "VmRSS", "VmSwap", "CoreDumping", "THP_enabled", "Uid", "Groups", "SigQ"):
            out.append(k)
    return " ".join(out)


def others(pid):
    out = ["task=%d" % len(os.listdir("/proc/%d/task" % pid)) if os.path.isdir("/proc/%d/task" % pid) else "task=none"]
    for n in ("cmdline", "maps", "statm", "wchan", "comm", "limits", "environ", "auxv", "mem", "smaps_rollup", "pagemap", "io"):
        s = read("/proc/%d/%s" % (pid, n))
        out.append("%s=%s" % (n, s.strip() if n in ("statm", "wchan") or re.fullmatch(r"E\d+", s) else ("some" if s else "empty")))
    for n in ("exe", "cwd", "root"):
        try:
            os.readlink("/proc/%d/%s" % (pid, n)); out.append(n + "=ok")
        except OSError as e:
            out.append("%s=E%d" % (n, e.errno))
    try:
        out.append("fd=%d" % len(os.listdir("/proc/%d/fd" % pid)))
    except OSError as e:
        out.append("fd=E%d" % e.errno)
    return " ".join(out)


def wchan(pid, tid=None):
    f = read("/proc/%d/%s" % (pid, "task/%d/stat" % tid if tid else "stat")).rsplit(") ", 1)[1].split()
    return "%s %s" % (f[0], f[32])


def child(f):
    pid = os.fork()
    if pid == 0:
        try:
            f()
        finally:
            os._exit(9)
    return pid


def threads(n, then):
    for _ in range(n):
        threading.Thread(target=time.sleep, args=(60,), daemon=True).start()
    then()


def show(name, f, kill=None):
    pid = child(f)
    if kill:
        time.sleep(0.3)
        os.kill(pid, kill)
    until(lambda: stat(pid)[0] in ("Z", "E2"))
    time.sleep(0.05)
    print(name)
    print("  stat  ", fields(pid))
    t = read("/proc/%d/task/%d/stat" % (pid, pid))
    print("  task  ", t.rsplit(") ", 1)[1].split()[0:1] + [t.rsplit(") ", 1)[1].split()[17]] if ") " in t else t)
    print("  status", status(pid))
    print("  others", others(pid))
    print("  waited", os.waitpid(pid, 0)[1], "then", stat(pid))


def lead_goes():
    # the first thread ends and another one lives on
    import ctypes
    c = ctypes.CDLL(None)
    threading.Thread(target=lambda: time.sleep(4), daemon=True).start()
    c.syscall(60, 0)


show("exit", lambda: os._exit(3))
show("killed", lambda: time.sleep(60), signal.SIGKILL)
show("exit with 3 more threads", lambda: threads(3, lambda: os._exit(4)))
show("killed with 3 more threads", lambda: threads(3, lambda: time.sleep(60)), signal.SIGKILL)

for n in (0, 3):
    pid = child(lambda: threads(n, lambda: time.sleep(60)))
    until(lambda: stat(pid)[17] == str(n + 1))
    time.sleep(0.3)
    print("asleep with %d more threads: whole" % n, wchan(pid), "one", [wchan(pid, int(t)) for t in sorted(os.listdir("/proc/%d/task" % pid))], "code", stat(pid)[49])
    os.kill(pid, 9)
    os.waitpid(pid, 0)
print("this one: whole", wchan(os.getpid()))

pid = child(lead_goes)
until(lambda: stat(pid)[0] == "Z")
f = stat(pid)
print("first thread gone, one lives: state", f[0], "threads", f[17] if len(f) > 17 else "?", "task", len(os.listdir("/proc/%d/task" % pid)))
ended, _ = os.waitpid(pid, os.WNOHANG)
print("  can be waited for:", ended != 0)
until(lambda: stat(pid)[17:18] == ["1"])
f = stat(pid)
print("  when that one ends: state", f[0], "threads", f[17] if len(f) > 17 else "?")
print("  waited", os.waitpid(pid, 0)[1])
print("DONE")
