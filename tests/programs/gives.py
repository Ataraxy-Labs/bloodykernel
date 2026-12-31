# The processor time of programs that give way, or hand each other a byte, is never more than the time that went by on the processors they had
import fcntl, os, resource, time
def used(who=resource.RUSAGE_SELF): x = resource.getrusage(who); return x.ru_utime + x.ru_stime
def other(f, *a):
    p = os.fork()
    if p == 0: f(*a); os._exit(0)
    return p
def spin(end):
    while time.monotonic() < end: pass
def gives(end):
    while time.monotonic() < end: os.sched_yield()
def talks(r, w, end):
    while time.monotonic() < end: os.write(w, b'x'); os.read(r, 1)
    os.write(w, b'x') # or the other one would wait for ever
def fits(name, make, processors, part):
    used(); before = used(resource.RUSAGE_CHILDREN); a = time.monotonic(); kids = make(a + 1.5)
    each = [(lambda x: x.ru_utime + x.ru_stime)(os.wait4(p, 0)[2]) for p in kids]
    went = time.monotonic() - a; took = used(resource.RUSAGE_CHILDREN) - before
    print(name, 'not more than there was', took <= went * processors * 1.03 + 0.05, 'nor for any one', max(each) <= went * 1.03 + 0.05, 'and not nothing', took >= went * part)
    if os.environ.get('SAY'): print(f'  {took:.2f} s of {went * processors:.2f}', [round(x, 2) for x in each])
def bursts(end):
    # the same for one that gives way by itself: a short stretch by both clocks, over and over
    more = 0
    while time.monotonic() < end:
        a = time.monotonic(); b = time.process_time()
        for _ in range(200): os.sched_yield()
        c = time.process_time() - b; t = time.monotonic() - a; more += c > t * 1.03 + 0.0005
        if os.environ.get('SAY') and c > t * 1.03 + 0.0005 and more < 3: print(f'  {c * 1e3:.2f} ms in {t * 1e3:.2f}', flush=True)
    os._exit(min(more, 1))
def looks(r, times):
    # as the threads of a pool do: called, it looks for work a few times, gives way in between, and lies down again
    while os.read(r, 1) == b'x':
        for _ in range(times): os.sched_yield()
def calls(w, n, end, pause):
    while time.monotonic() < end:
        os.write(w, b'x')
        for _ in range(pause): pass
    os.write(w, b'q' * n)
def pool(n, end, times, pause):
    r, w = os.pipe(); fcntl.fcntl(w, 1031, 4096); k = [other(looks, r, times) for _ in range(n)] + [other(calls, w, n, end, pause)]; os.close(r); os.close(w)
    return k
def pair(end):
    r, w = os.pipe(); s, v = os.pipe(); k = [other(talks, r, v, end), other(talks, s, w, end)]
    for x in (r, w, s, v): os.close(x)
    return k
all_ = os.sched_getaffinity(0); two = set(sorted(all_)[:2]); one = set(sorted(all_)[:1])
k = [other(bursts, time.monotonic() + 1.5) for _ in range(3)] + pool(2, time.monotonic() + 1.5, 32, 2000)
print('no stretch cost more than it took', [os.waitstatus_to_exitcode(os.waitpid(p, 0)[1]) for p in k][:3])
fits('eight that look for work', lambda e: pool(8, e, 32, 300), len(all_), 0.5)
os.sched_setaffinity(0, two)
fits('one that gives way beside one that computes', lambda e: [other(gives, e), other(spin, e)], len(two), 0.8)
os.sched_setaffinity(0, one)
fits('two that give way to each other', lambda e: [other(gives, e), other(gives, e)], 1, 0.5)
fits('two that send each other bytes, and one that computes', lambda e: pair(e) + [other(spin, e)], 1, 0.5)
fits('two that send each other bytes', pair, 1, 0.3)
