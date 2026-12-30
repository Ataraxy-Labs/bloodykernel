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
print('only told')
for n, k in KINDS.items():
    a, b = S.socketpair(*k) if k[0] == 1 else (S.socket(*k), None); d = a
    if b is None and k[1] == 1: l = S.socket(*k); l.bind(('', 0)); l.listen(); a.connect(l.getsockname()); b = l.accept()[0]
    elif b is None: b = S.socket(*k); b.bind(('::1' if k[0] == 10 else '127.0.0.1', 0)); a.connect(b.getsockname())
    f = lambda s: struct.unpack('9I', s.getsockopt(1, 55, 64)); was = f(a), f(b); a.send(b'x' * 1000); now = f(a), f(b)
    print('', n, 'words of a packet', number(a, 48), t(a.setsockopt, 1, 48, 1), 'its queue', t(a.setsockopt, 1, 56, 1), 'memory', len(a.getsockopt(1, 55, 64)), len(a.getsockopt(1, 55, 7)), t(a.setsockopt, 1, 55, 1), 'limits', all((x[1], x[3]) == (number(s, 8), number(s, 7)) for s, x in zip((a, b), now)),
          'before', [(x[0], x[2], x[8]) for x in was], 'a letter waits: to be read', now[1][0] >= 1000, 'on its way', now[0][2] >= 1000, 'lost', now[1][8], flush=True)
print('times'); s = S.socket(); r = lambda name, v: (v, t(s.setsockopt, 6, name, v), number(s, name, 6))
print(' until the first bytes', *[r(9, v) for v in (0, 1, 2, 3, 4, 7, 8, 15, 16, 60, 64, 127, 128, 247, 248, 1000, 29887, 100000, 0x7fffffff, -1, 5, -5)])
print(' after the end', number(s, 8, 6), *[r(8, v) for v in (0, 1, 60, 119, 120, 121, 65535, -1, -2, 5)], flush=True)
print('out of which device')
def info(ix, a='::1'): return S.inet_pton(10, a) + struct.pack('i', ix)
for n in 'tcp6', 'udp6', 'udp':
    s = S.socket(*KINDS[n]); print('', n, [(i, t(s.setsockopt, 41, 50, info(i))) for i in (0, 1, 9, -1)], 'too short', t(s.setsockopt, 41, 50, bytes(19)), t(s.setsockopt, 41, 50, b''), 'longer', t(s.setsockopt, 41, 50, bytes(30)), 'an address of nobody', t(s.setsockopt, 41, 50, info(0, '2001:db8::9')), 'asked', t(s.getsockopt, 41, 50, 20))
s = S.socket(10, 2); s.setsockopt(1, 62, 1); print(' tied to the first', [(i, t(s.setsockopt, 41, 50, info(i))) for i in (0, 1, 2)])
for to in '::1', '::ffff:127.0.0.1':
    for ix in 0, 1, 9:
        b = S.socket(10, 2); b.setsockopt(41, 26, 0); b.bind((to, 0)); b.settimeout(9); a = S.socket(10, 2); a.setsockopt(41, 50, info(ix)); r = t(a.sendto, b'hello', b.getsockname()); print(' to', to, 'out of', ix, r, b.recvfrom(9)[1][0] if r == 5 else '', flush=True)
