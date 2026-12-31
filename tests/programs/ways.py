# Two programs on one processor hand a word to each other and only give way while they wait, beside others that keep the kernel busy: each hand-over needs the other to get the processor at once,
# not when a turn's time is up
import mmap, os, time
m = mmap.mmap(-1, 4096); cpus = sorted(os.sched_getaffinity(0)); busy = []
for c in cpus[1:]:
    p = os.fork()
    if p == 0:
        os.sched_setaffinity(0, {c})
        while m[1] == 0: r, w = os.pipe(); os.close(r); os.close(w)
        os._exit(0)
    busy.append(p)
os.sched_setaffinity(0, {cpus[0]}); n = 500; best = 9.0
for _ in range(3):
    m[0] = 0; p = os.fork()
    if p == 0:
        for _ in range(n):
            while m[0] != 1: os.sched_yield()
            m[0] = 0
        os._exit(0)
    t = time.monotonic()
    for _ in range(n):
        m[0] = 1
        while m[0] != 0: os.sched_yield()
    best = min(best, time.monotonic() - t); os.waitpid(p, 0)
m[1] = 1
for p in busy: os.waitpid(p, 0)
if os.environ.get('SAY'): print('us a hand-over', round(best / n / 2 * 1e6, 1))
print('handed over', 2 * n * 3, 'times, at once:', best / n / 2 < 0.0004)
