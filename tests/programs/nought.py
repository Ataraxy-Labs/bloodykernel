# Memory that was only looked at holds nothing: what it costs, what it is once somebody writes, and that nobody else sees that
import ctypes, mmap, os, random, resource, threading
C = ctypes.CDLL(None, use_errno=True); PG = 4096; MB = 1 << 20
def new(n, prot=3): return mmap.mmap(-1, n, mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS, prot)
def at(m): return ctypes.addressof(ctypes.c_char.from_buffer(m))
def rss(): return int(open('/proc/self/statm').read().split()[1]) // 256
def free(): return int([l for l in open('/proc/meminfo') if l.startswith('MemFree')][0].split()[1]) >> 10
def look(m, step=PG): return sum(m[i] for i in range(0, len(m), step))
def about(x, y, by=6): return 'about %d' % y if abs(x - y) <= by else 'not %d but %d' % (y, x)
def smaps(a):
    on = False; o = {}
    for l in open('/proc/self/smaps'):
        w = l.split()
        if '-' in w[0] and w[0][-1] != ':': on = int(w[0].split('-')[0], 16) <= a < int(w[0].split('-')[1], 16)
        elif on and w[0] in ('Rss:', 'Anonymous:'): o[w[0]] = int(w[1]) >> 10
    return o
def clean(): m = new(4 * MB); m.madvise(15); ok = m[:] == bytes(4 * MB); m.close(); return ok
look(new(MB)); rss(); free()
for advice in (15, 14):
    m = new(128 * MB); m.madvise(advice); r, f = rss(), free()
    print('looked at 128 MB: sum', look(m), 'holds', about(rss() - r, 0), 'MB, free memory less by', about(f - free(), 0, 12))
    print('read by the kernel', os.write(os.open('/dev/null', 1), m), 'holds', about(rss() - r, 0))
    for i in range(0, 64 * MB, 2 * PG): m[i + 5] = 1 + i // PG % 250
    print('wrote to every other page of 64 MB: right', all(m[i:i + PG] == bytes(5) + bytes([1 + i // PG % 250]) + bytes(PG - 6) and m[i + PG:i + 2 * PG] == bytes(PG) for i in range(0, 64 * MB, 2 * PG)), 'sum behind', look(memoryview(m)[64 * MB:]), 'zeros still zeros', clean())
    if advice == 15: print('now it holds', about(rss() - r, 32), 'smaps', {k: about(v, 32) for k, v in smaps(at(m)).items()})
    del m
m = new(8 * MB); m.madvise(15); look(m)
p = os.pipe(); os.write(p[1], b'kernel'); print('the kernel writes', os.readv(p[0], [memoryview(m)[PG - 3:PG + 3]]), m[PG - 4:PG + 4], clean())
pid = os.fork()
if pid == 0:
    for i in range(0, 8 * MB, PG): m[i + 9] = 77
    os._exit(0 if m[PG - 3:PG] == b'ker' and clean() else 1)
print('child', os.waitpid(pid, 0)[1], 'parent sees none of it', all(m[i + 9] == 0 for i in range(0, 8 * MB, PG)), clean())
a = at(m)
print('read only', C.mprotect(ctypes.c_void_p(a), 8 * MB, 1), look(m, PG * 7) >= 0, C.mprotect(ctypes.c_void_p(a), 8 * MB, 3)); m[3 * PG] = 5; print(m[3 * PG], m[4 * PG], clean())
print('given back', C.madvise(ctypes.c_void_p(a), 8 * MB, 4), look(m), look(m, 1111))
r = rss(); k = new(32 * MB); k.madvise(15); look(k); print('locked', C.mlock(ctypes.c_void_p(at(k)), 32 * MB), 'holds', about(rss() - r, 32)); C.munlock(ctypes.c_void_p(at(k)), 32 * MB)
# the same page with other rights, at another place or in a child is still not held, and is held once it is written to
C.mremap.restype = ctypes.c_void_p; C.mmap.restype = ctypes.c_void_p
def raw(): return C.mmap(None, ctypes.c_size_t(32 * MB), 3, 0x22, -1, ctypes.c_long(0))
del k; r = rss(); a = ctypes.c_void_p(raw()); C.madvise(a, 32 * MB, 15); k = (ctypes.c_char * (32 * MB)).from_address(a.value); [k[i] for i in range(0, 32 * MB, PG)]; C.mprotect(a, 32 * MB, 1); k[5]; one = about(rss() - r, 0); C.mprotect(a, 32 * MB, 3); k[5]; two = about(rss() - r, 0)
to = raw(); b = C.mremap(a, ctypes.c_size_t(32 * MB), ctypes.c_size_t(32 * MB), 3, ctypes.c_void_p(to)); v = (ctypes.c_char * (32 * MB)).from_address(b)
print('read only: holds', one, 'again for writing', two, 'moved', b == to, about(rss() - r, 0), 'zeros', v.raw == bytes(32 * MB))
q = os.pipe(); pid = os.fork()
if pid == 0:
    c = rss(); x = v.raw == bytes(32 * MB); one = about(rss() - c, 0); C.mprotect(ctypes.c_void_p(b), 32 * MB, 1); C.mprotect(ctypes.c_void_p(b), 32 * MB, 3); ctypes.memset(b, 7, 16 * MB); os.write(q[1], ('child: zeros %s holds %s after writing half %s' % (x, one, about(rss() - c, 16))).encode()); os._exit(0)
os.waitpid(pid, 0); print(os.read(q[0], 200).decode()); print('parent: holds', about(rss() - r, 0), 'zeros', v.raw == bytes(32 * MB))
ctypes.memset(b, 7, 16 * MB); print('after writing half', about(rss() - r, 16), 'right', v.raw == b'\7' * (16 * MB) + bytes(16 * MB))
# threads: a reader that has the page of zeros in view has to see what another one writes there; and many writers at once
bad = 0
for n in range(300):
    m = new(4 * PG); m.madvise(15); seen = []
    def reader():
        m[2 * PG]; go.set(); i = 0
        while m[2 * PG] == 0 and i < 20000000: i += 1
        seen.append(m[2 * PG])
    go = threading.Event(); t = threading.Thread(target=reader); t.start(); go.wait(); m[2 * PG] = 9; t.join(); bad += seen != [9]
print('a reader that missed a write', bad, clean())
m = new(16 * MB); m.madvise(15); v = memoryview(m)
def work(k):
    g = random.Random(k); ps = list(range(k, 4096, 4)); g.shuffle(ps); z = bytes(PG)
    for p in ps:
        if v[p * PG:p * PG + PG] != z: wrong.append(p)
        os.preadv(num, [v[p * PG + 100 * k:p * PG + 100 * k + 8]], p * 8 % 4096)
        for q in (p ^ 1, p ^ 2): v[q * PG + 200]
wrong = []; num = os.memfd_create('n'); os.write(num, bytes(1 + i % 255 for i in range(PG + 8)))
ts = [threading.Thread(target=work, args=(k,)) for k in range(4)]; [t.start() for t in ts]; [t.join() for t in ts]
src = bytes(1 + i % 255 for i in range(PG + 8)); ok = True
for p in range(4096):
    k = p % 4; w = bytearray(PG); w[100 * k:100 * k + 8] = src[p * 8 % 4096:p * 8 % 4096 + 8]; ok &= m[p * PG:p * PG + PG] == w
print('four threads: wrong', len(wrong), 'all right', ok, clean())
