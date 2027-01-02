# Memory far apart is touched by many threads at once, so that each touch needs new tables; others unmap what was touched, and forks copy it. Every byte has to be right, and no table may stay behind
import ctypes, mmap, os, random, threading
M = 1 << 21; G = 1 << 30
L = ctypes.CDLL(None, use_errno=True); L.mmap.restype = ctypes.c_void_p; L.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]; L.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
def new(n, at=0, prot=3): a = L.mmap(at or None, n, prot, 0x4022 | (0x100000 if at else 0), -1, 0); assert a != ctypes.c_void_p(-1).value, ctypes.get_errno(); return a
word = lambda a: ctypes.c_uint64.from_address(a)
def free():
    for l in open('/proc/meminfo'):
        if l.startswith('MemFree'): return int(l.split()[1])
os.path.exists('/proc/meminfo') or os.system('/bin/busybox mount -t proc proc /proc')
def crowd(n, f):
    bar = threading.Barrier(n); T = [threading.Thread(target=lambda i=i: (bar.wait(), f(i))) for i in range(n)]
    [t.start() for t in T]; [t.join() for t in T]
def pte(): return int([l for l in open('/proc/self/status') if l.startswith('VmPTE')][0].split()[1])
bad = []
# 1. four threads, each its own page of the same new 2 MB; small areas, so that no 2 MB page fits
def same(step, rounds):
    for r in range(rounds):
        base = 0x100000000000 + r % 7 * 512 * G
        spots = [new(65536, base + k * step + M // 2) for k in range(24)]
        def go(i):
            for s in spots: word(s + i * 4096).value = s + i; word(s + (i + 4) * 4096).value += 1
        crowd(4, go)
        for s in spots:
            if [word(s + i * 4096).value for i in range(16)] != [s + i for i in range(4)] + [1] * 4 + [0] * 8: bad.append(('same', step, r))
        for s in spots: L.munmap(s, 65536)
for name, step in ('2 MB', M), ('1 GB', G), ('512 GB', 512 * G): same(step, 12); print('apart by', name, 'wrong', len(bad), flush=True)
# 2. read first, then written: the page of zeros, then one of its own
def first(i):
    r = random.Random(i)
    for k in range(40):
        s = new(8192, 0x200000000000 + (i * 64 + k) * G)
        if word(s).value or word(s + 4096).value: bad.append('not empty')
        word(s).value = k + 1
        if word(s).value != k + 1 or word(s + 4096).value: bad.append('read first')
        L.munmap(s, 8192)
crowd(4, first); print('read, then written: wrong', len(bad), flush=True)
# 3. large areas come and go (their tables go with them) while neighbours get new ones
def big(i):
    r = random.Random(i)
    for k in range(25):
        a = new(64 << 20, 0x300000000000 + i * G); at = sorted(r.sample(range(32), 9))
        for x in at: word(a + x * M + r.randrange(512) * 4096).value = 7
        b = new(40960, 0x300000000000 + i * G + (64 << 20) + M)
        word(b).value = k; L.munmap(a, 64 << 20)
        if word(b).value != k: bad.append('big')
        L.munmap(b, 40960)
crowd(4, big); print('large ones come and go: wrong', len(bad), flush=True)
# 4. a file of one's own, written far apart, and forks that write where only the parent was
f = os.memfd_create('x'); os.write(f, bytes(range(256)) * 256)
L.mmap.argtypes[3] = ctypes.c_int
def kid(k):
    spots = [new(16384, 0x400000000000 + j * G) for j in range(30)]
    for s in spots[::2]: word(s).value = s
    m = [mmap.mmap(f, 65536, mmap.MAP_PRIVATE) for _ in range(6)]
    p = os.fork()
    if p == 0:
        ok = all(word(s).value == (0 if j % 2 else s) for j, s in enumerate(spots))
        for s in spots: word(s + 4096).value = 5
        for x in m: x[4096] = 9; ok = ok and x[4097] == 1 and x[0] == 0
        os._exit(0 if ok and all(word(s + 4096).value == 5 for s in spots) else 1)
    for s in spots: word(s + 8192).value = 6
    if os.waitpid(p, 0)[1]: bad.append('kid')
    if any(word(s + 4096).value for s in spots) or m[0][4096]: bad.append('parent')
    for s in spots: L.munmap(s, 16384)
for k in range(20): kid(k)
print('forks: wrong', len(bad), flush=True)
# 5. programs that end give every table back
def ends(n):
    for _ in range(n):
        p = os.fork()
        if p == 0:
            for j in range(60): word(new(4096, 0x500000000000 + j * G)).value = 1
            n = pte(); os._exit(0 if 480 <= n else 1)
        if os.waitpid(p, 0)[1]: bad.append('VmPTE')
ends(20); a = free(); ends(150); b = free()
print('tables are told of: wrong', len(bad)); print('all given back', a - b < 20000)
if os.environ.get('SAY'): print('   kB gone', a - b, 'VmPTE', pte())
