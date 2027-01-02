"""How much room a file system says it has, and that this much goes in: the root, one in memory, and an overlay on top of that. Prints what must be equal on Linux."""
import ctypes, errno, os, subprocess, sys
L = ctypes.CDLL(None, use_errno=True); MB = 1 << 20
def ok(name, bad): print(name, "ok" if not bad else f"BAD {bad}", flush=True)
def mount(s, d, t, o=""): os.makedirs(d, exist_ok=True); return ctypes.get_errno() if L.mount(s, d.encode(), t, 0, o.encode()) else 0
def room(p): s = os.statvfs(p); return s.f_blocks * s.f_frsize, s.f_bavail * s.f_bsize
def write(p, most):
    "fills a file until nothing goes in any more, or there are `most` bytes; how many, and what the last write said"
    f = os.open(p, os.O_CREAT | os.O_WRONLY); n = 0; b = b"q" * (MB // 4)
    try:
        while n < most: n += os.write(f, b)
        return n, 0
    except OSError as e: return n, e.errno
    finally: os.close(f)
ram = [int(l.split()[1]) * 1024 for l in open("/proc/meminfo") if l.startswith("MemTotal")][0]
def small(d, slack):
    a = room(d); write(d + "/z", 8 * MB); b = room(d); os.unlink(d + "/z"); c = room(d)
    return [x for x in ((a[1] > a[0] and ("more free than there is", a)), (abs(a[1] - b[1] - 8 * MB) > slack and ("8 MB took", a[1] - b[1])), (abs(a[1] - c[1]) > slack and ("not given back", a[1] - c[1]))) if x]
def full(d, slack):
    a = room(d)[1]; n, e = write(d + "/z", 1 << 40); left = room(d)[1]; again = write(d + "/y", 1)
    os.unlink(d + "/z"); os.path.exists(d + "/y") and os.unlink(d + "/y"); c = room(d)[1]
    return [x for x in ((e != errno.ENOSPC and errno.errorcode.get(e, e)), (abs(a - n) > slack and ("said", a, "took", n)), (left > slack and ("still said", left)), (d != "/tmp/vacant" and again != (0, errno.ENOSPC) and ("then", again)), (abs(a - c) > slack and ("not given back", a - c))) if x]
os.makedirs("/tmp/vacant", exist_ok=True)
ok("the root, 8 MB", small("/tmp/vacant", MB))
# only where the root lies in memory: a real disk is not ours to fill
ok("the root, all of it", full("/tmp/vacant", ram // 16) if room("/tmp/vacant")[0] <= ram else [])
ok("a program after that", subprocess.run([sys.executable, "-c", "x = bytearray(64 << 20)"]).returncode)
r = mount(b"t", "/tmp/up", b"tmpfs", "size=24m"); ok("in memory", [r] if r else small("/tmp/up", 0) + full("/tmp/up", 0))
for d in ("/tmp/up/u", "/tmp/up/w", "/tmp/lo"): os.makedirs(d, exist_ok=True)
r = mount(b"o", "/tmp/ov", b"overlay", "lowerdir=/tmp/lo,upperdir=/tmp/up/u,workdir=/tmp/up/w")
# some kernels are built without it
if r == errno.ENODEV: ok("an overlay", []); ok("one that is only read", []); sys.exit()
ok("an overlay", [r] if r else [x for x in [room("/tmp/ov") != room("/tmp/up") and (room("/tmp/ov"), room("/tmp/up"))] if x] + small("/tmp/ov", 0) + full("/tmp/ov", 0))
r = mount(b"o", "/tmp/o2", b"overlay", "lowerdir=/tmp/up/u:/tmp/lo"); ok("one that is only read", [r] if r else [x for x in [room("/tmp/o2") != room("/tmp/up") and (room("/tmp/o2"), room("/tmp/up"))] if x])
