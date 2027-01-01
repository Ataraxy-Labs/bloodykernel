# A filter that says which of the listeners at one port (SO_REUSEPORT) gets a packet: SO_ATTACH_REUSEPORT_CBPF
import ctypes, errno, fcntl, os, socket, struct
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s: fcntl.ioctl(s, 0x8914, struct.pack('16sH14x', b'lo', 0x49)) # up
CBPF, EBPF, DETACH = 51, 52, 68
def prog(*code):
    b = ctypes.create_string_buffer(b''.join(struct.pack('HBBI', *c) for c in code)); return struct.pack('HxxxxxxQ', len(code), ctypes.addressof(b)), b
RET = lambda k: [(0x06, 0, 0, k)]
BYTE0 = [(0x30, 0, 0, 0), (0x16, 0, 0, 0)]
CPU = [(0x20, 0, 0, 0xfffff000 + 36), (0x16, 0, 0, 0)]
LEN = [(0x80, 0, 0, 0), (0x16, 0, 0, 0)]
def put(s, code, name=CBPF, cut=None):
    p, keep = prog(*code)
    try: s.setsockopt(1, name, p if cut is None else p[:cut]); return 'ok'
    except OSError as e: return errno.errorcode[e.errno]
def sock(fam=socket.AF_INET, typ=socket.SOCK_DGRAM, port=None, shared=1, listen=True):
    s = socket.socket(fam, typ); s.setsockopt(1, 15, shared)
    if port is not None:
        s.bind(('::1' if fam == socket.AF_INET6 else '127.0.0.1', port))
        if typ == socket.SOCK_STREAM and listen: s.listen(99)
    s.setblocking(False); return s
def came(s):
    k = 0
    try:
        while True: s.accept()[0].close() if s.type == socket.SOCK_STREAM else s.recv(99); k += 1
    except BlockingIOError: return k
def many(fam, typ, n):
    out = [sock(fam, typ, 0)]
    while len(out) < n: out.append(sock(fam, typ, out[0].getsockname()[1]))
    return out[0].getsockname(), out
def send(to, fam, typ, data, n=1):
    for _ in range(n):
        c = socket.socket(fam, typ)
        if typ == socket.SOCK_STREAM: c.connect(to); held.append(c)
        else: c.sendto(data, to); c.close()
held = []
U, T = socket.SOCK_DGRAM, socket.SOCK_STREAM
for typ in U, T:
    n = 'udp' if typ == U else 'tcp'
    print(n, 'not shared, not bound', put(sock(typ=typ, shared=0), RET(0)))
    print(n, 'shared, not bound', put(sock(typ=typ), RET(0)))
    print(n, 'not shared, bound', put(sock(typ=typ, port=0, shared=0), RET(0)))
    s = sock(typ=typ, port=0, shared=0); s.setsockopt(1, 15, 1); print(n, 'shared after bound', put(s, RET(0)))
    print(n, 'bound, not listening', put(sock(typ=typ, port=0, listen=False), RET(0)))
    s = sock(typ=typ, port=0)
    print(n, 'bad code', put(s, [(0xffff, 0, 0, 0)]), 'no end', put(s, [(0x30, 0, 0, 0)]), 'empty', put(s, []), 'short', put(s, RET(0), cut=8))
    try: s.setsockopt(1, DETACH, 0); print('detach ok')
    except OSError as e: print(n, 'nothing to take away', errno.errorcode[e.errno])
print('unix', put(socket.socket(socket.AF_UNIX, T), RET(0)))
for fam in socket.AF_INET, socket.AF_INET6:
    for typ in U, T:
        n = ('udp' if typ == U else 'tcp') + ('6' if fam == socket.AF_INET6 else '')
        to, all_ = many(fam, typ, 4)
        for k in 0, 1, 2, 3:
            print(n, 'always', k, put(all_[(k + 1) % 4], RET(k)), end=' '); send(to, fam, typ, b'x', 12); print([came(s) for s in all_])
        print(n, 'beyond the last', put(all_[0], RET(4)), end=' '); send(to, fam, typ, b'x', 60); print(sum(came(s) for s in all_))
        # the second leaves: the last takes its place
        print(n, 'always 1', put(all_[0], RET(1)), end=' '); all_[1].close(); send(to, fam, typ, b'x', 5); print([came(s) for s in (all_[0], all_[2], all_[3])])
        new = sock(fam, typ, to[1]); print(n, 'one more', end=' '); send(to, fam, typ, b'x', 5); print([came(s) for s in (all_[0], all_[2], all_[3], new)], put(new, RET(3)), end=' '); send(to, fam, typ, b'x', 5); print([came(s) for s in (all_[0], all_[2], all_[3], new)])
        try: all_[0].setsockopt(1, DETACH, 0); r = 'ok'
        except OSError as e: r = errno.errorcode[e.errno]
        send(to, fam, typ, b'x', 90); g = [came(s) for s in (all_[0], all_[2], all_[3], new)]; print(n, 'taken away', r, sum(g), min(g) > 0)
        for s in (all_[0], all_[2], all_[3], new): s.close()
        if typ == U:
            to, all_ = many(fam, typ, 4); print(n, 'first byte', put(all_[0], BYTE0))
            for k in 2, 0, 3, 1: send(to, fam, typ, bytes([k]) + b'abc', 3); print(k, [came(s) for s in all_])
            print(n, 'length', put(all_[0], LEN)); print([send(to, fam, typ, b'z' * k) or [came(s) for s in all_] for k in (0, 1, 2, 3)])
            print(n, 'nothing to read', put(all_[0], BYTE0)); send(to, fam, typ, b'', 2); print([came(s) for s in all_])
            os.sched_setaffinity(0, {0}); print(n, 'processor', put(all_[0], CPU)); send(to, fam, typ, b'x', 4); print([came(s) for s in all_])
            for s in all_: s.close()
