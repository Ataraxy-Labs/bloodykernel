# memory files: may they be run, and what their seals say
import ctypes, os, errno, fcntl, stat
L = ctypes.CDLL(None, use_errno=True)
def mk(fl, n=b'x'):
    ctypes.set_errno(0); r = L.memfd_create(n, fl); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def T(n, f):
    try: r = f()
    except OSError as e: r = errno.errorcode[e.errno]
    print(n, r, flush=True)
def look(fl):
    f = mk(fl)
    if isinstance(f, str): return f
    o = [oct(stat.S_IMODE(os.fstat(f).st_mode)), hex(fcntl.fcntl(f, 1034))]
    for m in (0o777, 0o600, 0o644):
        try: os.fchmod(f, m); o.append(oct(stat.S_IMODE(os.fstat(f).st_mode)))
        except OSError as e: o.append(errno.errorcode[e.errno])
    try: fcntl.fcntl(f, 1033, 0x20); o.append(hex(fcntl.fcntl(f, 1034)))
    except OSError as e: o.append(errno.errorcode[e.errno])
    try: os.fchmod(f, 0o755); o.append('x ok')
    except OSError as e: o.append(errno.errorcode[e.errno])
    os.close(f); return o
for fl in (0, 1, 2, 3, 8, 9, 10, 0x10, 0x11, 0x12, 0x18, 0x1a, 0x20, 0x40, 0x80, 0x100): T('flags %#x' % fl, lambda: look(fl))
def runs(fl, mode=None):
    f = mk(fl); os.write(f, open('/bin/busybox', 'rb').read()) if os.path.exists('/bin/busybox') else os.write(f, b'#!/bin/true\n')
    if mode is not None: os.fchmod(f, mode)
    p = os.fork()
    if p == 0:
        try: os.execv('/proc/self/fd/%d' % f, ['true'])
        except OSError as e: os._exit(e.errno)
    return os.waitstatus_to_exitcode(os.waitpid(p, 0)[1])
T('run', lambda: runs(0)); T('run, exec', lambda: runs(0x10)); T('run, sealed', lambda: runs(8)); T('run, mode taken away', lambda: runs(0x12, 0o600))
T('long name', lambda: mk(0, b'n' * 250)); T('name that fits', lambda: isinstance(mk(0, b'n' * 249), int))
def seal(fl, mode, *seals):
    f = mk(fl); os.fchmod(f, mode); o = []
    for s in seals:
        try: fcntl.fcntl(f, 1033, s); o.append(hex(fcntl.fcntl(f, 1034)))
        except OSError as e: o.append(errno.errorcode[e.errno])
    for g in (lambda: os.write(f, b'x'), lambda: os.ftruncate(f, 9), lambda: os.fchmod(f, 0o666), lambda: os.fchmod(f, 0o777)):
        try: o.append(g())
        except OSError as e: o.append(errno.errorcode[e.errno])
    return o
T('no more running, of one that may run', lambda: seal(2, 0o755, 0x20)); T('of one that may not', lambda: seal(2, 0o644, 0x20)); T('one after the other', lambda: seal(2, 0o600, 2, 4, 0x20, 1, 8))
T('unknown seals', lambda: seal(2, 0o600, 0x40, 0x100, 0)); T('future writes', lambda: seal(2, 0o600, 0x10))
def ro(): f = mk(2); g = os.open('/proc/self/fd/%d' % f, os.O_RDONLY); return fcntl.fcntl(g, 1033, 2)
T('through a handle for reading', ro)
import mmap
def maps(s):
    f = mk(2); os.ftruncate(f, 4096); a = mmap.mmap(f, 4096); o = []
    try: fcntl.fcntl(f, 1033, s); o.append('sealed')
    except OSError as e: o.append(errno.errorcode[e.errno])
    a[0] = 65; o.append(os.pread(f, 1, 0))
    for fl, pr in ((1, 3), (1, 1), (2, 3)):
        try: mmap.mmap(f, 4096, fl, pr); o.append('ok')
        except OSError as e: o.append(errno.errorcode[e.errno])
    o.append(L.fallocate(f, 3, 0, 4096)); return o
T('mapped, then no future writes', lambda: maps(0x10)); T('mapped, then no writes', lambda: maps(8))
def later(s, pr, gone=False):
    f = mk(2); os.ftruncate(f, 4096); L.mmap.restype = ctypes.c_void_p; o = []
    a = None if s & 0x100 else L.mmap(None, 4096, pr, 1, f, 0)
    if gone: L.munmap(ctypes.c_void_p(a), 4096)
    try: fcntl.fcntl(f, 1033, s & 63); o.append('sealed')
    except OSError as e: o.append(errno.errorcode[e.errno])
    if a is None: a = L.mmap(None, 4096, pr, 1, f, 0)
    if not gone: ctypes.set_errno(0); L.mprotect(ctypes.c_void_p(a), 4096, 3); o.append(ctypes.get_errno())
    return o
T('mapped for reading first', lambda: later(8, 1)); T('mapped and let go', lambda: later(8, 3, True)); T('made writable later', lambda: later(0x108, 1)); T('and with future writes', lambda: [later(0x110, 1), later(0x10, 1)])
