# work and memory follow from what is there, not from how far out it lies or how long a chain is; and what changes in between is looked at again
import array, base64, ctypes, errno, fcntl, mmap, os, select, signal, socket, struct, time, zlib
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; P = 4096
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(n), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 or r < -4095 else errno.errorcode[ctypes.get_errno()]
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
def user(f): # what an ordinary user is told, or the signal he ends with
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.setgroups([]); os.setresgid(1000, 1000, 1000); os.setresuid(1000, 1000, 1000)
        try: o = repr(f())
        except OSError as e: o = errno.errorcode[e.errno]
        os.write(w, o.encode()); os._exit(0)
    os.close(w); b = b''
    while x := os.read(r, 999): b += x
    os.close(r); s = os.waitpid(p, 0)[1]; return b.decode() or s
def e(f):
    try: return f()
    except OSError as x: return errno.errorcode[x.errno]
def soon(f): # for what Linux does a little later
    for _ in range(100):
        if f(): return True
        time.sleep(.1)
    return False
def free(): os.sync(); return int([l for l in open('/proc/meminfo') if l.startswith('MemFree')][0].split()[1]) >> 10
os.makedirs('/tmp/t', exist_ok=True); c.mount(b't', b'/tmp/t', b'tmpfs', 0, None); os.chdir('/tmp/t'); os.umask(0)

# mremap of nothing makes a second place for shared memory; put onto the first place it finds nothing left
def onto():
    b = sc(9, 0, 16 * P, 0, 0x22, -1, 0); sc(11, b, 16 * P); s = sc(9, b, P, 3, 0x31, -1, 0); r = sc(25, s, 0, P, 3, s); return r, sc(11, b, 16 * P)
T('mremap onto itself', lambda: user(onto))

# a folder that gets another parent is written to, and one must be allowed to; a file is not, nor a folder that stays
def folders():
    for d, m, u in (('all', 0o777, 0), ('mine', 0o777, 1000), ('all/his', 0o755, 0), ('all/his2', 0o755, 0), ('all/own', 0o755, 1000), ('mine/x', 0o777, 1000), ('mine/y', 0o777, 0)): os.mkdir(d, m); os.chown(d, u, u)
    os.close(os.open('all/file', 64, 0o600)); os.close(os.open('mine/file2', 64, 0o600)); swap = lambda a, b: sc(316, -100, a, -100, b, 2); to = lambda a, b: sc(82, a, b)
    return user(lambda: [to(b'all/his', b'all/hers'), to(b'all/hers', b'mine/hers'), to(b'all/hers', b'mine/file2'), to(b'all/hers', b'mine/x'), to(b'all/own', b'mine/own'), to(b'all/file', b'mine/file'), swap(b'all/his2', b'mine/x'), swap(b'mine/x', b'all/his2'), swap(b'mine/file', b'all/his2'), swap(b'all/hers', b'all/his2'), swap(b'mine/x', b'all'), to(b'mine/y', b'all/y')]), sorted(os.listdir('all')), sorted(os.listdir('mine'))
T('folders that move', folders)

# room for more than there is: an answer at once, and nothing is kept of the attempt
def room():
    os.mkdir('small'); c.mount(b't', b'small', b'tmpfs', 0, b'size=1m'); h = os.open('small/f', 66); g = os.open('f', 66); os.pwrite(h, b'x', 9 * P); os.pwrite(g, b'x', 1 << 40); at = free(); t = time.time(); s = lambda f: (os.fstat(f).st_size, os.fstat(f).st_blocks)
    r = [sc(285, h, 0, 0, 1 << 21), sc(285, h, 1, 5 * P, 1 << 50), s(h), sc(285, g, 0, 0, 1 << 40), sc(285, g, 1, P, 1 << 60), sc(285, g, 0, 1 << 40, 1 << 62), s(g), sc(285, h, 0, 0, 1 << 19), s(h), sc(285, h, 3, P, 1 << 60), s(h)]
    q = time.time() - t < 20; os.close(h); os.close(g); sc(166, b'small', 0); os.unlink('f'); return r, q, soon(lambda: at - free() < 9)
T('fallocate', room)
