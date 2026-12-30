# Options of sockets: the device one is tied to, what is only told, times that are rounded, and where IPv6 datagrams go out
import errno, os, socket as S, struct
os.path.exists('/bin/busybox') and os.system('/bin/busybox ifconfig lo 127.0.0.1 up')
def t(f, *a):
    try: r = f(*a); return 'ok' if r is None else r
    except OSError as e: return errno.errorcode[e.errno]
KINDS = {'tcp': (2, 1), 'tcp6': (10, 1), 'udp': (2, 2), 'udp6': (10, 2), 'unix': (1, 1), 'letters': (1, 2)}
def number(s, name, level=1): r = t(s.getsockopt, level, name, 4); return struct.unpack('i', r)[0] if isinstance(r, bytes) and len(r) == 4 else r
def capless(f):
    "f() without the right to raw packets"
    import ctypes; L = ctypes.CDLL(None); r, w = os.pipe(); p = os.fork()
    if p == 0:
        h = struct.pack('II', 0x20080522, 0); b = ctypes.create_string_buffer(24); L.capget(h, b); x = list(struct.unpack('6I', b.raw)); x[0] &= ~(1 << 13); x[1] &= ~(1 << 13); L.capset(h, struct.pack('6I', *x)); os.write(w, repr(f()).encode()); os._exit(0)
    os.waitpid(p, 0); return os.read(r, 999).decode()
print('tied to a device')
for n, k in KINDS.items():
    s = S.socket(*k); get = lambda room=16: t(s.getsockopt, 1, 25, room); r = [get(), get(2)]
    for d in b'lo', b'nothere0', b'nothere0\0', b'averylongnameofadevice', b'lo\0rest', b'', b'lo\0', b'\0': r += [(d, t(s.setsockopt, 1, 25, d), get(), number(s, 62))]
    print('', n, *r)
    print('  by number', [(i, t(s.setsockopt, 1, 62, i), number(s, 62), get(), get(15), get(0)) for i in (1, 7777, 0, -1, 1, -1)])
def twice(): s = S.socket(); return [t(s.setsockopt, 1, 62, i) for i in (1, 1, -1, 0)] + [t(s.setsockopt, 1, 25, d) for d in (b'nothere0', b'lo', b'')] + [t(S.socket().setsockopt, 1, 62, -1)]
print(' without the right to raw packets', capless(twice), flush=True)
