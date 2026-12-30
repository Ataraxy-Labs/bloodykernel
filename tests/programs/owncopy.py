# a file is written over, gets holes and grows, while others make copies of its pages by writing to a private mapping of it: a copy holds what was in the file while it was made, and never anything else
import ctypes, mmap, os, random, sys, tempfile, threading, time
L = ctypes.CDLL(None, use_errno=True); L.mmap.restype = ctypes.c_void_p; L.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]; L.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
SEC = float(sys.argv[2]) if len(sys.argv) > 2 else 6 # with a folder the counts are printed too
P = 4096; N = 24; MINE, OTHERS = 0xAA, 0xEE # what who has a copy writes to it, and what lies in the memory of somebody who has nothing to do with the file
def word(): return ctypes.c_uint64.from_buffer(mmap.mmap(-1, P))
def told(w, x): os.write(w, repr(x).encode().ljust(2000)); os._exit(0)
def copier(path, clock, end, w, seed, crew):
    random.seed(seed); n = moved = 0; wrong = []; h = os.open(path, os.O_RDONLY)
    while time.time() < end:
        at = L.mmap(None, N * P, 3, 2, h, 0); a = {}; q = random.sample(range(N), 6); after = {}
        if crew: # two threads come to each page at the same time, each for its half
            t = [threading.Thread(target=lambda o: [ctypes.memset(at + i * P + o, MINE, 16) for i in q], args=(o,)) for o in (0, 2048)]
            first = clock.value; [x.start() for x in t]; [x.join() for x in t]; last = clock.value
        for i in q:
            if crew: a[i], after[i] = first, last
            else: a[i] = clock.value; ctypes.memset(at + i * P, MINE, 16); after[i] = clock.value
        for i in q:
            b = ctypes.string_at(at + i * P, P); n += 1; moved += a[i] != after[i]
            may = {k % 100 + 1 for k in range(a[i] // 2, (after[i] + 1) // 2 + 1)}
            if after[i] != a[i] or a[i] & 1: may.add(0) # a hole may have been there meanwhile
            if b[:16] != bytes([MINE]) * 16 or crew and b[2048:2064] != bytes([MINE]) * 16 or not set(b[16:2048] + b[2064:]) <= may:
                if len(wrong) < 3: wrong.append((i, sorted(set(b))[:6], sorted(may)[:6], b[:2].hex(), b[2048:2050].hex()))
        L.munmap(at, N * P)
    told(w, (n, moved, wrong))
def neighbour(end, w):
    n = 0
    while time.time() < end: m = mmap.mmap(-1, 64 * P); m.write(bytes([OTHERS]) * (64 * P)); m.close(); n += 1
    told(w, (n * 100, 0, []))
def round(path, crew):
    clock = word(); r, w = os.pipe(); end = time.time() + SEC; h = os.open(path, os.O_RDWR | os.O_CREAT); k = 0; bad = []
    os.pwrite(h, b'\1' * (N * P), 0)
    for j in range(3):
        if os.fork() == 0: copier(path, clock, end, w, j, crew) if j < 2 else neighbour(end, w)
    while time.time() < end:
        clock.value = 2 * k + 1; k += 1; new = bytes([k % 100 + 1]) * (N * P)
        if k % 4 == 0: L.fallocate(h, 3, ctypes.c_long(0), ctypes.c_long(N * P)) # its pages are free now, and somebody else's soon
        if k % 7 == 0: os.pwrite(h, b'x', random.randrange(N, 9000) * P) # the list of its pages is made longer, and lies elsewhere from now on
        os.pwrite(h, new, 0); clock.value = 2 * k
        if k % 7 == 3: os.ftruncate(h, N * P)
        if os.pread(h, N * P, 0) != new: bad.append(k)
        if k % 8 == 0: time.sleep(.0005 * random.randrange(4))
    for _ in range(3): os.wait()
    all_ = [eval(os.read(r, 2000).decode()) for _ in range(3)]; os.close(h); os.unlink(path)
    if sys.argv[1:]: sys.stderr.write('%d changes, copied %s, of these while something changed %s\n' % (k, [x[0] for x in all_], [x[1] for x in all_]))
    return k > 20 and all(x[0] > 20 for x in all_), bad[:3], [y for x in all_ for y in x[2]][:4]
top = tempfile.mkdtemp(dir=sys.argv[1] if len(sys.argv) > 1 else None)
print('a program with one thread', *round(top + '/one', False), flush=True)
print('two threads', *round(top + '/two', True), flush=True)
os.rmdir(top)
