# A new mapping goes into the highest hole that is big enough, however the holes came about; and finding it costs no more when a program has a thousand ranges.
import ctypes, random, time
L = ctypes.CDLL(None)
L.mmap.restype = ctypes.c_void_p
L.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
L.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
P = 4096
new = lambda n, prot=3: L.mmap(None, n, prot, 0x4022, -1, 0)

def maps():
    return [tuple(int(x, 16) for x in l.split()[0].split('-')) for l in open('/proc/self/maps') if 'vsyscall' not in l]

# Python maps and unmaps things of its own meanwhile, so a hole only counts when it was there before and still is.
random.seed(5)
SIZES = [1, 2, 3, 4, 7, 8, 9, 16, 17, 31, 33, 64, 100]
ours, wrong, tried = [], [], 0
for step in range(700):
    if ours and random.random() < 0.45:
        a, n = ours.pop(random.randrange(len(ours)))
        kind = random.randrange(3)
        if kind == 0 or n < 3:
            L.munmap(a, n * P)
        elif kind == 1:                                     # the middle goes, both ends stay
            L.munmap(a + P, (n - 2) * P); ours += [(a, 1), (a + (n - 1) * P, 1)]
        else:                                               # the end goes
            L.munmap(a + P, (n - 1) * P); ours.append((a, 1))
        continue
    n = random.choice(SIZES)
    before = maps()
    a = new(n * P, random.choice([1, 3]))
    ours.append((a, n)); tried += 1
    after = maps(); still = {(x[1], y[0]) for x, y in zip(after, after[1:])}
    for (s0, e0), (s1, e1) in zip(before, before[1:]):      # a higher hole that would have done
        if e0 > a and s1 <= max(x + k * P for x, k in ours) and s1 - e0 >= n * P and (e0, s1) in still: wrong.append((step, n, (s1 - e0) // P)); break
print('placed', tried > 300, 'in a lower hole than need be', len(wrong), wrong[:3])
for a, n in ours: L.munmap(a, n * P)

def cost():                                                 # more than there is room for: a search and nothing else
    best = 9
    for _ in range(9):
        t = time.perf_counter()
        for _ in range(200): r = new(120 << 40)
        best = min(best, time.perf_counter() - t)
    return best, r == 2 ** 64 - 1
a = new(3 * P); L.munmap(a + P, P)                          # a small hole above everything that comes
few, none = cost()
kept = [new(16 * P, 1 + i % 2 * 2) for i in range(12000)]
many, still = cost()
print('no room', none, still, 'and with twelve thousand ranges that is found in less than two and a half times the time', many < 2.5 * few)
