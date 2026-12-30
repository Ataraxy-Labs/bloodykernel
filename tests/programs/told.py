# What status, statm and smaps say of a program's memory: whose pages they are. In steps of 100 pages, rounded to 20.
import ctypes, os
L = ctypes.CDLL(None); L.mmap.restype = ctypes.c_void_p; V = ctypes.c_void_p; Z = ctypes.c_size_t; P = 4096; N = 100 * P
fd = os.memfd_create('told'); os.write(fd, b'x' * N)
def now():
    d = {x.split(':')[0]: x.split()[1] for x in open('/proc/self/status') if x[:2] == 'Vm' or x[:3] == 'Rss'}
    s = list(map(int, open('/proc/self/statm').read().split()))
    return [int(d['RssAnon']) // 4, (int(d['RssFile']) + int(d['RssShmem'])) // 4, int(d['VmData']) // 4, s[1], s[2], s[5]]
def range_(a):
    on = False; d = {}
    for x in open('/proc/self/smaps'):
        w = x.split()
        if '-' in w[0] and w[0][-1] != ':': b, e = (int(y, 16) for y in w[0].split('-')); on = b <= a < e
        elif on and w[1].isdigit(): d[w[0]] = int(w[1]) // 4
    return [d[k] for k in ('Rss:', 'Pss:', 'Anonymous:')]
def r20(v): return [round(x / 20) * 20 for x in v]
def step(name, f, a=None):
    x = now(); r = f(); y = now(); a = a or r
    print('%-24s own %4d files %4d data %4d | all %4d files %4d data %4d |' % ((name,) + tuple(r20([j - i for i, j in zip(x, y)]))), 'all %d share %d own %d' % tuple(r20(range_(a))), flush=True); return r
def ask(flags, f=-1): return L.mmap(None, Z(N), 3, flags, f, Z(0))
def look(a): L.memchr(V(a), 0, Z(N)); return a
def fill(a, n=100): ctypes.memset(a, 1, n * P); return a
gap = L.mmap(None, Z(P), 0, 0x22, -1, Z(0)); now(); range_(gap); r20(now())
for _ in range(3): b = fill(ask(0x22)); now(); range_(b); L.munmap(V(b), Z(N))
b = step('a private file', lambda: look(ask(2, fd)))
step('40 pages written', lambda: fill(b, 40), b)
step('now read only', lambda: L.mprotect(V(b), Z(N), 1), b)
c = step('a shared file', lambda: look(ask(1, fd)))
step('written', lambda: fill(c), c)
s = step('shared with children', lambda: fill(ask(0x21)))
