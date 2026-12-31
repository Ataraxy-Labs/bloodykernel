# Whoever wakes a word finds exactly those who wait for it, in the order they came, beside a thousand who wait for other words, and as fast as alone
import ctypes, mmap, os, struct, threading, time, warnings
warnings.simplefilter("ignore") # that a child of several threads may hang: this one only waits
threading.stack_size(65536)
c = ctypes.CDLL(None, use_errno=True); sc = c.syscall; P = ctypes.c_void_p
area = mmap.mmap(-1, 1 << 20); base = ctypes.addressof(ctypes.c_char.from_buffer(area)) # shared: a child has it, too
def word(i): return P(base + 4 * i)
def wait(i, bits=0xffffffff, own=128): return sc(202, word(i), 9 | own, 0, None, None, ctypes.c_uint(bits))
def wake(i, n=1, bits=0xffffffff, own=128): return sc(202, word(i), 10 | own, n, None, None, ctypes.c_uint(bits))
def asleep(t):
    # in its call, and not on the way there
    for _ in range(2000):
        if open('/proc/self/task/%d/stat' % t.native_id).read().rsplit(')', 1)[1].split()[0] == 'S': break
        time.sleep(.001)
    time.sleep(.02)
came = []
def sleeper(name, f, *a):
    t = threading.Thread(target=lambda: (f(*a), came.append(name)), daemon=True); t.start(); asleep(t); return t
def seen(n):
    end = time.monotonic() + 10
    while len(came) < n and time.monotonic() < end: time.sleep(.001)
    time.sleep(.02); r = list(came); came.clear(); return r
def one_by_one(i, n):
    r = []
    for _ in range(n): r += [wake(i)] + seen(1)
    return r
def pingpong():
    a, b = threading.Lock(), threading.Lock(); a.acquire(); b.acquire()
    def other():
        for _ in range(800): a.acquire(); b.release()
    t = threading.Thread(target=other); t.start(); s = time.perf_counter()
    for _ in range(800): a.release(); b.acquire()
    s = time.perf_counter() - s; t.join(); return s
def all_of_it(where):
    for x in 'abc': sleeper(x, wait, 7)
    print(where, 'in the order they came', one_by_one(7, 3), 'nobody left', wake(7))
    # words with the same place in their page
    for k in range(1, 5): sleeper(k, wait, 7 + 1024 * k)
    print(where, 'same place, other page', wake(7, 9), one_by_one(7 + 2048, 1), one_by_one(7 + 4096, 1), one_by_one(7 + 1024, 1), one_by_one(7 + 3072, 1))
    for x, b in (('one', 1), ('two', 2), ('both', 3), ('four', 4)): sleeper(x, wait, 9, b)
    print(where, 'by bits', wake(9, 1, 8), wake(9, 1, 2), seen(1), wake(9, 9, 1), sorted(seen(2)), wake(9, 9), seen(1))
    for x in 'abcde': sleeper(x, wait, 11)
    print(where, 'moved', sc(202, word(11), 3 | 128, 1, P(2), word(900), 0), seen(1), 'there', wake(900, 9), sorted(seen(2)), 'still here', wake(11, 9), sorted(seen(2)))
    v = b''.join(struct.pack('<QQII', 0, base + 4 * i, 130, 0) for i in (20, 1300, 70)); keep = ctypes.create_string_buffer(v)
    got = []; sleeper('v', lambda: got.append(sc(449, keep, 3, 0, None, 0))); sleeper('w', wait, 1300)
    print(where, 'one of three words', wake(1300, 9), sorted(seen(2)), got, wake(20, 9), wake(70, 9))
    sleeper('few', wait, 13); [sleeper('few', wait, 13) for _ in range(5)]
    print(where, 'two of six, then the others', wake(13, 2), len(seen(2)), wake(13, 99), len(seen(4)))
    p = os.fork()
    if p == 0: wait(30, own=0); os._exit(5)
    time.sleep(.2); n = wake(30, own=0); print(where, 'another program', n, os.waitstatus_to_exitcode(os.waitpid(p, 0)[1]))
all_of_it('alone')
alone = min(pingpong() for _ in range(5))
idle = [threading.Thread(target=wait, args=(5000 + 3 * i,), daemon=True) for i in range(1000)]
for t in idle: t.start()
time.sleep(1)
all_of_it('beside a thousand')
beside = min(pingpong() for _ in range(5))
print('beside a thousand not twice as slow', beside < 2 * alone)
if os.environ.get('SAY'): print('  ', alone / 800 * 1e6, beside / 800 * 1e6)
print('each woken by its own word', sum(wake(5000 + 3 * i) for i in range(1000)))
for t in idle: t.join(30)
print('left', sum(t.is_alive() for t in idle))
