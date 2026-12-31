# Two programs that send each other a byte and hardly compute have their share of a processor beside one that only computes, and leave it its own
import os, threading, time
def other(f, *a):
    p = os.fork()
    if p == 0: f(*a); os._exit(0)
    return p
def spin(end):
    while time.monotonic() < end: pass
def talks(r, w, end):
    while time.monotonic() < end: os.write(w, b'x'); os.read(r, 1)
    os.write(w, b'x') # or the other one would wait for ever
def threads(end):
    # the same between two threads, by a lock each
    a = threading.Lock(); b = threading.Lock(); a.acquire(); b.acquire()
    def half(mine, his):
        while time.monotonic() < end: his.release(); mine.acquire()
        his.release()
    t = threading.Thread(target=half, args=(b, a)); t.start(); a.acquire()
    while time.monotonic() < end: b.release(); a.acquire()
    b.release(); t.join()
def pair(end):
    r, w = os.pipe(); s, v = os.pipe(); k = [other(talks, r, v, end), other(talks, s, w, end)]
    for x in (r, w, s, v): os.close(x)
    return k
def ring(end):
    # three who hand a byte round
    p = [os.pipe() for _ in range(3)]; k = [other(talks, p[i][0], p[(i + 1) % 3][1], end) for i in range(3)]
    for x in p: os.close(x[0]); os.close(x[1])
    return k
def pairs(name, make, n):
    # and several such, among themselves
    a = time.monotonic(); sets = [make(a + 1.5) for _ in range(n)]
    t = [sum((lambda x: x.ru_utime + x.ru_stime)(os.wait4(p, 0)[2]) for p in k) for k in sets]
    print(name, 'each at least half of a fair share', all(x >= sum(t) / n / 2 for x in t))
    if os.environ.get('SAY'): print('  ', [round(x, 2) for x in t])
def share(name, make, others):
    a = time.monotonic(); talk = make(a + 1.5); work = [other(spin, a + 1.5) for _ in range(others)]
    t = [(lambda x: x.ru_utime + x.ru_stime)(os.wait4(p, 0)[2]) for p in talk + work]
    mine = sum(t[:len(talk)]) / sum(t); fair = 1 / (1 + others)
    print(name, 'at least half of a fair share', mine >= fair / 2, 'the others too', all(x / sum(t) >= fair / 2 for x in t[len(talk):]))
    if os.environ.get('SAY'): print(f'  {mine:.2f} of all', [round(x, 2) for x in t])
os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
share('two programs beside one that computes', pair, 1)
share('two programs beside three that compute', pair, 3)
share('two threads beside one that computes', lambda e: [other(threads, e)], 1)
share('three in a ring beside one that computes', ring, 1)
pairs('three pairs', pair, 3)
pairs('three programs of two threads', lambda e: [other(threads, e)], 3)
pairs('two rings', ring, 2)
