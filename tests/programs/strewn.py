# Lists of parts (writev, readv, sendmsg, recvmsg) that lie across pages, end at the last byte of memory, or are wrong somewhere in the middle.
import ctypes, mmap, os, socket, struct
C = ctypes.CDLL(None, use_errno=True)
PG = 4096
def room(pages, hole):
    """`pages` pages to use and, behind them, one nobody may touch."""
    m = mmap.mmap(-1, (pages + 1) * PG)
    at = ctypes.addressof(ctypes.c_char.from_buffer(m))
    if hole and C.mprotect(ctypes.c_void_p(at + pages * PG), PG, 0): raise OSError(ctypes.get_errno())
    return m, at
def said(n): return n if n >= 0 else "error %d" % ctypes.get_errno()
def call(name, fd, at, n): ctypes.set_errno(0); return said(getattr(C, name)(fd, ctypes.c_void_p(at), n))
data, d = room(16, False)
data[:16 * PG] = bytes((i * 7 + i // 251) & 255 for i in range(16 * PG))
lists, l = room(5, True)
def put(at, parts):
    for i, (a, n) in enumerate(parts): data_at = at - l + i * 16; lists[data_at:data_at + 16] = struct.pack("<QQ", a & (1 << 64) - 1, n & (1 << 64) - 1)
def pieces(n, step=37): return [(d + i * step, (i * 5) % step) for i in range(n)]
def want(parts): return b"".join(data[a - d:a - d + n] for a, n in parts)
for off in [0, 8, 1, 15, PG - 16, PG - 8, PG - 1, PG - 24]:
    for n in [1, 2, 255, 256, 257, 1024]:
        ps = pieces(n); put(l + off, ps)
        f = os.memfd_create("x")
        k = call("writev", f, l + off, n)
        good = os.pread(f, 1 << 20, 0) == want(ps)
        back, b = room(16, False)
        put(l + off, [(a - d + b, m) for a, m in ps]); os.lseek(f, 0, 0)
        r = call("readv", f, l + off, n)
        again = all(back[a - d:a - d + m] == data[a - d:a - d + m] for a, m in ps)
        print("list at", off, "of", n, "wrote", k, good, "read", r, again)
        os.close(f)
f = os.memfd_create("y")
end = l + 5 * PG
for n in [1, 3, 300]:
    for over in [0, 1, 8, 16]:
        put(end - n * 16, pieces(n))
        print("list of", n, "ends", over, "bytes too late:", call("writev", f, end - n * 16 + over, n))
bad = {"length": (d, -1), "place": (-4096, 5), "nowhere": (16, 5), "empty nowhere": (16, 0), "empty far": (-4096, 0)}
for name, x in bad.items():
    for i in [0, 1, 255, 256, 299]:
        ps = pieces(300); ps[i] = x; put(l + 8, ps); os.ftruncate(f, 0); os.lseek(f, 0, 0)
        print(name, "at", i, call("writev", f, l + 8, 300), os.fstat(f).st_size)
ps = pieces(300); ps[2] = (-4096, 5); ps[280] = (d, -1); put(l + 8, ps); print("a wrong place, then a wrong length:", call("writev", f, l + 8, 300))
put(end - 2 * 16, [(d, -1), (d, 3)]); print("wrong, then off the end:", call("writev", f, end - 2 * 16, 3))
put(end - 2 * 16, [(d, 3), (d, 3)]); print("right, then off the end:", call("writev", f, end - 2 * 16, 3))
print("too many:", call("writev", f, l, 1025), "none:", call("writev", f, l, 0), "none, nowhere:", call("writev", f, 16, 0))
a, b = socket.socketpair()
for off in [0, 8, PG - 8]:
    ps = pieces(700); put(l + off, ps); back, at = room(16, False)
    head = ctypes.create_string_buffer(struct.pack("<QIIQQQQii", 0, 0, 0, l + off, 700, 0, 0, 0, 0))
    k = said(C.sendmsg(a.fileno(), head, 0))
    put(l + off, [(x - d + at, m) for x, m in ps])
    r = said(C.recvmsg(b.fileno(), head, 0))
    print("message, list at", off, k, r, all(back[x - d:x - d + m] == data[x - d:x - d + m] for x, m in ps))
