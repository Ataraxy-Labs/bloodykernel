"""Memory that is mapped anew is what was asked for, for the thread that asked and for one on another processor that knew what lay there before; and what a program reaches for wrongly is told to it. Prints what must be equal on Linux."""
import ctypes, errno, mmap, os, random, resource, signal, threading, time, warnings; warnings.simplefilter("ignore")
L = ctypes.CDLL(None, use_errno=True); M = L.mmap; M.restype = ctypes.c_void_p; M.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
U = L.munmap; U.argtypes = [ctypes.c_void_p, ctypes.c_size_t]; S = L.memset; S.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_size_t]
PG = 4096; FAIL = ctypes.c_void_p(-1).value; os.makedirs("/tmp/anew", exist_ok=True); path = "/tmp/anew/f"; N = 64
def ok(name, bad): print(name, "ok" if not bad else f"BAD {bad}", flush=True)
def at(a): return ctypes.string_at(a, 1)[0]
with open(path, "wb") as f:
    for k in range(N): f.write(bytes([k + 1]) * PG)
fd = os.open(path, os.O_RDWR); ro = os.open(path, os.O_RDONLY); pr, pw = os.pipe(); cpus = sorted(os.sched_getaffinity(0))

# what is asked for wrongly
def why(a): return errno.errorcode[ctypes.get_errno()] if a == FAIL else "mapped"
two = M(None, 2 * PG, 3, 0x22, -1, 0)
for name, a in (("no length", (None, 0, 3, 0x22, -1, 0)), ("neither shared nor private", (None, PG, 3, 0x20, -1, 0)), ("no such file", (None, PG, 3, 2, 999, 0)), ("a pipe", (None, PG, 1, 2, pr, 0)),
                ("crooked offset", (None, PG, 1, 2, fd, 100)), ("crooked place", (two + 7, PG, 1, 0x32, -1, 0)), ("shared writing, opened to read", (None, PG, 3, 1, ro, 0)), ("private writing, opened to read", (None, PG, 3, 2, ro, 0)),
                ("taken already", (two, PG, 3, 0x100022, -1, 0)), ("more than there is", (None, 1 << 47, 3, 0x22, -1, 0))): print(name + ":", why(M(*a)))

# a child reaches for what it may not have: how it ends
def ends(f):
    p = os.fork()
    if p == 0:
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0)); f(); os._exit(0)
    s = os.waitpid(p, 0)[1]; return signal.Signals(os.WTERMSIG(s)).name if os.WIFSIGNALED(s) else os.WEXITSTATUS(s)
none = M(None, PG, 0, 0x22, -1, 0); read = M(None, PG, 1, 0x22, -1, 0); past = M(None, (N + 2) * PG, 3, 1, fd, 0); gone = M(None, PG, 3, 0x22, -1, 0); U(gone, PG)
for name, f in (("reads nothing", lambda: at(none)), ("reads what is gone", lambda: at(gone)), ("writes what is for reading", lambda: S(read, 1, 1)), ("reads what is for reading", lambda: at(read)), ("reads past the file", lambda: at(past + N * PG)),
                ("writes past the file", lambda: S(past + (N + 1) * PG, 1, 1)), ("reads the file", lambda: at(past)), ("runs what is not to be run", ctypes.CFUNCTYPE(ctypes.c_int)(two))): print(name + ":", ends(f))

# a handler is told where, maps a page there, and the program goes on as if it had always been
seen = []; room = M(None, N * PG, 0, 0x22, -1, 0)
@ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.POINTER(ctypes.c_uint64), ctypes.c_void_p)
def caught(s, info, _):
    a = info[2]; seen.append((s, info[1] & 0xffffffff, (a - room) // PG)); M(a & -PG, PG, 3, 0x32, -1, 0)
class Act(ctypes.Structure): _fields_ = [("f", ctypes.c_void_p), ("mask", ctypes.c_uint8 * 128), ("flags", ctypes.c_int), ("back", ctypes.c_void_p)]
L.sigaction(11, ctypes.byref(Act(ctypes.cast(caught, ctypes.c_void_p).value, flags=4)), None)
for k in range(0, N, 3): S(room + k * PG + 8, k + 1, 8)
ok("told where, and goes on", [v for v, k in zip(seen, range(0, N, 3)) if v != (11, 2, k)] or len(seen) - len(range(0, N, 3)) or [k for k in range(0, N, 3) if at(room + k * PG + 8) != k + 1 or at(room + k * PG) != 0]); L.signal(11, None)

# a second thread, on another processor, never stops looking at one page while the first maps something else there. It must not sleep: a processor that changes programs forgets by itself.
# mov rax, [rdi]; mov al, [rax]; mov [rsi], al; inc qword [rdx]; cmp byte [rcx], 0; je start; ret
code = mmap.mmap(-1, PG, prot=7); code.write(bytes.fromhex("488b078a00880648ff0280390074f1c3")); V = ctypes.c_uint64; where = V(two); got = ctypes.c_uint8(); turns = V(); stop = ctypes.c_uint8(); S(two, 1, 1)
looks = ctypes.CFUNCTYPE(None, *[ctypes.c_void_p] * 4)(ctypes.addressof(ctypes.c_char.from_buffer(code)))
def second(): os.sched_setaffinity(0, {cpus[-1]}); looks(*(ctypes.addressof(x) for x in (where, got, turns, stop)))
th = threading.Thread(target=second); th.start(); os.sched_setaffinity(0, {cpus[0]})
def other(a):
    "what it sees there once it has looked anew"
    where.value = a; n = turns.value + 3
    while turns.value < n: pass
    return got.value
r = random.Random(5); p = M(None, 4 * PG, 3, 0x22, -1, 0); bad = []
for i in range(3000):
    k = r.randrange(4); n = r.randrange(N); how = r.choice((0x12, 0x11, 0x32, 0x8012)); other(p + k * PG)
    if M(p + k * PG, PG, 3, how, -1 if how == 0x32 else fd, 0 if how == 0x32 else n * PG) != p + k * PG: bad.append((i, "errno", ctypes.get_errno())); break
    want = 0 if how == 0x32 else n + 1
    if r.random() < .5:
        x = at(p + k * PG)
        if x != want: bad.append((i, "mine", x, want))
    x = other(p + k * PG)
    if x != want: bad.append((i, "the other's", x, want))
    if how != 0x11: # a first write gives the page a copy of its own, and the other has to hear of it
        S(p + k * PG, 200 + k, 1); x = other(p + k * PG)
        if x != 200 + k: bad.append((i, "after a write", x, 200 + k))
ok("mapped anew under a second thread", bad[:5])

# after a fork each page is both's until one writes: the parent's second thread sees what the parent wrote, the child what was there
q = M(None, N * PG, 3, 0x22, -1, 0); bad = []
for i in range(12):
    for k in range(N): S(q + k * PG, i + 1, 1)
    for k in range(N): other(q + k * PG)
    a, b = os.pipe(); c, d = os.pipe(); child = os.fork()
    if child == 0: os.read(a, 1); os.write(d, bytes(at(q + k * PG) for k in range(N))); os._exit(0)
    for k in range(N):
        S(q + k * PG, 100 + i, 1); x = other(q + k * PG)
        if x != 100 + i: bad.append((i, k, x))
    os.write(b, b"x"); theirs = os.read(c, N); os.waitpid(child, 0)
    if theirs != bytes([i + 1]) * N: bad.append((i, "child", theirs[:8]))
    for h in (a, b, c, d): os.close(h)
ok("written after a fork", bad[:5])
stop.value = 1; th.join(); os.sched_setaffinity(0, set(cpus))

# memory that others have used comes back empty, in small pieces and in large ones, while a timer rings
rang = [0]
def ring(*_): rang[0] += 1
signal.signal(signal.SIGALRM, ring); signal.setitimer(signal.ITIMER_REAL, .002, .002); bad = []; rounds = 0; until = time.time() + 1.5
while rounds < 60 or time.time() < until:
    size = r.choice((1, 3, 17, 200, 512, 1500, 5000)) * PG; a = M(None, size, 3, 0x22 | r.choice((0, 0, 0x8000)), -1, 0); rounds += 1
    if a == FAIL: bad.append((rounds, ctypes.get_errno())); break
    step = PG * r.choice((1, 1, 2, 7))
    for o in range(0, size, step):
        if at(a + o + r.randrange(PG)): bad.append((rounds, size // PG, o // PG, "not empty")); break
    S(a, 255, size)
    if at(a + size - 1) != 255 or at(a + size // 2) != 255: bad.append((rounds, size // PG, "lost"))
    U(a, size)
signal.setitimer(signal.ITIMER_REAL, 0); ok("empty again", bad[:5]); print("the timer rang:", rang[0] > 50)
# what was written down for a shared one is in the file
g = M(None, N * PG, 3, 1, fd, 0)
for k in range(N): S(g + k * PG + 9, 77, 2)
U(g, N * PG); ok("in the file", [k for k in range(N) if os.pread(fd, 4, k * PG + 8) != bytes([k + 1, 77, 77, k + 1])][:5])
print("end")
