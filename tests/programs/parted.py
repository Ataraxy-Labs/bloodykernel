"""Parts of mapped memory get other rights, by chance, and get them back: the list of ranges, what each page allows, and what lies in it. Prints what must be equal on Linux."""
import ctypes, mmap, os, random, signal
L = ctypes.CDLL(None, use_errno=True); M = L.mmap; M.restype = ctypes.c_void_p; M.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
P = L.mprotect; P.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int]; U = L.munmap; U.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
PG = 4096; N = 48; os.makedirs("/tmp/parted", exist_ok=True); path = "/tmp/parted/f"
def ok(name, bad): print(name, "ok" if not bad else f"BAD {bad}", flush=True)
def fill(k): return bytes([k + 1]) * PG
with open(path, "wb") as f:
    for k in range(N + 2): f.write(fill(k))
fd = os.open(path, os.O_RDWR); ro = os.open(path, os.O_RDONLY)
def maps(a, n):
    "the ranges between a and a + n pages, as (first page, pages, rights, page of the file or None)"
    o = []
    for l in open("/proc/self/maps"):
        r, how, off, dev, ino = l.split()[:5]; x, y = (int(v, 16) for v in r.split("-"))
        if y > a and x < a + n * PG: o.append(((x - a) // PG, (y - x) // PG, how, int(off, 16) // PG if int(ino) else None))
    return o
def told(rights, kind, first):
    "the same from what we asked for: neighbours that are alike are one range"
    o = []; k = 0
    while k < len(rights):
        e = k
        while e < len(rights) and rights[e] == rights[k]: e += 1
        r = rights[k]; o.append((k, e - k, ("r" if r & 1 else "-") + ("w" if r & 2 else "-") + ("x" if r & 4 else "-") + ("s" if kind == "shared" else "p"), None if kind == "plain" else first + k)); k = e
    return o
def may(a, write):
    "whether a page can be read or written, asked of the kernel, which answers EFAULT; a child writes, so nothing here changes"
    r, w = os.pipe()
    try:
        if not write: n = L.write(w, ctypes.c_void_p(a), 1)
        else: os.write(w, b"z"); n = L.read(r, ctypes.c_void_p(a), 1)
        return n == 1
    finally: os.close(r); os.close(w)
random.seed(7)
for kind in ("plain", "private", "shared"):
    for touched in (False, True):
        # a page of another kind on either side, so that no neighbour of ours is joined to it
        base = M(None, (N + 2) * PG, 1, 0x21, -1, 0); a = base + PG
        flags = {"plain": 0x32, "private": 0x12, "shared": 0x11}[kind]
        assert M(a, N * PG, 3, flags, -1 if kind == "plain" else fd, 0 if kind == "plain" else PG) == a
        if touched:
            for k in range(N): ctypes.memset(a + k * PG, k + 2, 64)
        rights = [3] * N; bad = []; wrong = []
        for step in range(1500):
            x = random.randrange(N); n = random.choice((1, 1, 1, 2, 3, 7, N)); n = min(n, N - x); r = random.choice((1, 3, 3, 3, 0, 5, 7))
            if P(a + x * PG, n * PG, r) != 0: bad.append((step, "errno", ctypes.get_errno())); break
            rights[x:x + n] = [r] * n
            if step % 5 == 0 or step > 1400:
                got = [v for v in maps(a, N) if 0 <= v[0] < N]
                if got != told(rights, kind, 1): bad.append((step, got[:4], told(rights, kind, 1)[:4])); break
            k = random.randrange(N)
            if may(a + k * PG, False) != bool(rights[k] & 1): wrong.append((step, k, rights[k], "read"))
        for k in range(N if touched else 0): # a first write to a part of its own would keep Linux from joining it again
            if may(a + k * PG, True) != bool(rights[k] & 2): wrong.append((k, rights[k], "write"))
        ok(f"{kind} {'touched' if touched else 'untouched'}: ranges", bad); ok(f"{kind} {'touched' if touched else 'untouched'}: rights", wrong[:5])
        P(a, N * PG, 1); got = maps(a, N); ok(f"{kind} {'touched' if touched else 'untouched'}: one again", [v for v in got if 0 <= v[0] < N] != told([1] * N, kind, 1) and got)
        want = (lambda k: k + 2) if touched or kind != "plain" else (lambda k: 0)
        lost = [k for k in range(N) if ctypes.string_at(a + k * PG + 1, 63) != bytes([want(k)]) * 63]; ok(f"{kind} {'touched' if touched else 'untouched'}: what lies there", lost[:5])
        U(base, (N + 2) * PG)
# a file opened for reading only, shown to others: no writing, and what stands before it changes all the same
base = M(None, 6 * PG, 0, 0x22, -1, 0); M(base, 2 * PG, 1, 0x32, -1, 0); M(base + 2 * PG, 2 * PG, 1, 0x11, ro, 0)
print("read only:", P(base, 4 * PG, 3), ctypes.get_errno(), [v[1:3] for v in maps(base, 6) if 0 <= v[0] < 5])
U(base + 3 * PG, PG); M(base + 2 * PG, PG, 1, 0x32, -1, 0)
print("a gap:", P(base, 6 * PG, 3), ctypes.get_errno(), [v[:3] for v in maps(base, 3) if 0 <= v[0] < 3])
# the file's name goes while parts of it are mapped, and each part goes: then its room comes back
def free(): return next(int(l.split()[1]) for l in open("/proc/meminfo") if l.startswith("MemFree")) * 1024
big = "/tmp/parted/big"; h = os.open(big, os.O_RDWR | os.O_CREAT); os.write(h, b"q" * (4 << 20)); full = free()
c = M(None, 4 << 20, 3, 1, h, 0); os.close(h); os.unlink(big)
for k in range(0, 1024, 2): P(c + k * PG, PG, 1)
n1 = len(maps(c, 1024)); kept = free() - full < 2 << 20
for k in range(0, 1024, 2): P(c + k * PG, PG, 3)
n2 = len([v for v in maps(c, 1024) if 0 <= v[0] < 1024]); there = ctypes.string_at(c + (3 << 20), 3)
print("parts", n1, "then", n2, "kept", kept, there); U(c, 4 << 20); print("room back", free() - full > 2 << 20)
print("end")
