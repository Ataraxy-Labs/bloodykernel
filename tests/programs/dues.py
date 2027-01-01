"""Timers and alarms, alone and beside each other: what goes off, how late, and who still gets a processor. Prints what must be equal on Linux."""
import os, signal, time, subprocess, threading, ctypes, select, sys
def ok(name, good, what=""): print(name, "ok" if good else f"BAD {what}", flush=True)
# a far timer of somebody else, as `timeout` sets it, all along
far = subprocess.Popen(["timeout", "600", "sleep", "500"])
def spin(s):
    e = time.monotonic() + s; n = 0
    while time.monotonic() < e: n += 1
    return n
def busy(n, s):
    ps = []
    for _ in range(n):
        p = os.fork()
        if p == 0: spin(s); os._exit(0)
        ps.append(p)
    return ps
cpus = os.cpu_count()
# every processor computes, and a timer of a program that computes, one that sleeps and a plain sleeper come in time
ps = busy(cpus, 3)
late = []
def h(s, f): late.append(time.monotonic() - due[0])
due = [0]; signal.signal(signal.SIGALRM, h)
for d in (0.002, 0.01, 0.03, 0.07, 0.2):
    due[0] = time.monotonic() + d; n = len(late); signal.setitimer(signal.ITIMER_REAL, d)
    while len(late) == n: pass
ok("own timer, computing", len(late) == 5 and max(late) < 0.1, late)
late.clear()
signal.pthread_sigmask(signal.SIG_BLOCK, [signal.SIGALRM]) # it may come before we sleep
for d in (0.002, 0.01, 0.03, 0.07, 0.2):
    due[0] = time.monotonic() + d; signal.setitimer(signal.ITIMER_REAL, d); got = signal.sigtimedwait([signal.SIGALRM], 5); late.append(time.monotonic() - due[0] if got else 9)
signal.pthread_sigmask(signal.SIG_UNBLOCK, [signal.SIGALRM])
ok("own timer, asleep", len(late) == 5 and max(late) < 0.1, late)
w = []
for d in (0.002, 0.01, 0.03, 0.07, 0.2):
    t = time.monotonic(); time.sleep(d); w.append(time.monotonic() - t - d)
ok("sleeper", max(w) < 0.1, w)
for p in ps: os.waitpid(p, 0)
# one that repeats
late.clear(); due[0] = time.monotonic(); signal.setitimer(signal.ITIMER_REAL, 0.02, 0.02); spin(1.0); signal.setitimer(signal.ITIMER_REAL, 0)
ok("repeats", 40 <= len(late) <= 50, len(late))
n = len(late); spin(0.1); ok("taken back", len(late) == n)
# a near one after a far one, a far one after a near one, and the far one taken away
late.clear(); signal.setitimer(signal.ITIMER_REAL, 500); due[0] = time.monotonic() + 0.03; old = signal.setitimer(signal.ITIMER_REAL, 0.03); spin(0.3)
ok("nearer", len(late) == 1 and 499 < old[0] <= 500 and late[0] < 0.1, late)
# alarm(1) of a child, which computes, kills it in time; timeout kills what computes
def killed(f):
    t = time.monotonic(); p = os.fork()
    if p == 0:
        signal.signal(signal.SIGALRM, signal.SIG_DFL); f(); spin(20); os._exit(0)
    s = os.waitpid(p, 0)[1]; return os.WIFSIGNALED(s) and os.WTERMSIG(s) == 14, time.monotonic() - t
ps = busy(cpus, 2); g, t = killed(lambda: signal.alarm(1)); ok("alarm(1)", g and 0.9 < t < 1.3, (g, t))
for p in ps: os.waitpid(p, 0)
t = time.monotonic(); r = subprocess.run(["timeout", "0.5", sys.executable, "-c", "while 1: pass"]).returncode; t = time.monotonic() - t
ok("timeout 0.5", r == 124 and 0.45 < t < 1.5, (r, t))
# more programs than processors: each has its share, with the far timer there
t = time.monotonic(); rd = []
for _ in range(cpus * 2):
    a, b = os.pipe(); p = os.fork()
    if p == 0: os.write(b, str(spin(2)).encode()); os._exit(0)
    os.close(b); rd.append((a, p))
v = []
for a, p in rd: v.append(int(os.read(a, 64))); os.waitpid(p, 0)
ok("shares", max(v) < 3 * min(v), v)
# who wakes up while every processor computes has one soon
ps = busy(cpus, 2); a, b = os.pipe(); c, d = os.pipe(); p = os.fork()
if p == 0:
    while os.read(a, 1) != b"x": os.write(d, b"y")
    os._exit(0)
m = []
for _ in range(40):
    time.sleep(0.01); t = time.monotonic(); os.write(b, b"a"); os.read(c, 1); m.append(time.monotonic() - t)
os.write(b, b"x"); os.waitpid(p, 0)
for q in ps: os.waitpid(q, 0)
m.sort(); ok("woken soon", m[20] < 0.05, m[20])
far.terminate(); far.wait(); print("end")
