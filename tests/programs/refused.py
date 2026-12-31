# A datagram nobody takes: who hears of it, by poll, by the next call, and from the list of errors (IP_RECVERR, IPV6_RECVERR)
import errno, fcntl, select, socket, struct
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s: fcntl.ioctl(s, 0x8914, struct.pack('16sH14x', b'lo', 0x49)) # up
Q = 0x2000 # MSG_ERRQUEUE
def free(fam, host):
    s = socket.socket(fam, socket.SOCK_DGRAM); s.bind((host, 0)); p = s.getsockname()[1]; s.close(); return p
def polled(s):
    p = select.poll(); p.register(s, 1); r = p.poll(200); return r[0][1] if r else 0
def tried(f):
    try: return f()
    except OSError as e: return errno.errorcode[e.errno]
def pending(s): return s.getsockopt(1, 4)
def listed(s, port, n=2000, room=512):
    r = tried(lambda: s.recvmsg(n, room, Q))
    if isinstance(r, str): return r
    data, side, flags, who = r; out = []
    for level, kind, b in side:
        if len(b) < 16: out.append((level, kind, len(b))); continue
        e = struct.unpack('IBBBBII', b[:16]); out.append((level, kind, len(b), errno.errorcode.get(e[0]), e[1:], b[16:18].hex(), b[18:].hex()))
    return len(data), data[:6], hex(flags), who[0], who[1] == port, out
for fam, host, level, name in (socket.AF_INET, '127.0.0.1', 0, 11), (socket.AF_INET6, '::1', 41, 25):
    print('==', host)
    def new(on=1):
        s = socket.socket(fam, socket.SOCK_DGRAM); s.bind((host, 0)); s.setblocking(False)
        if on: s.setsockopt(level, name, 1)
        return s
    port = free(fam, host); to = (host, port); other = (host, free(fam, host))
    s = new(0); print('not asked: said', s.sendto(b'one', to), 'poll', polled(s), 'pending', pending(s), 'list', listed(s, port), 'read', tried(lambda: s.recv(9)))
    s = new(0); s.connect(to); print('connected, not asked: said', s.send(b'one'), 'poll', polled(s), 'list', listed(s, port), 'read', tried(lambda: s.recv(9)), 'then', polled(s))
    s = new(0); s.connect(to); print('connected, named the same: said', s.sendto(b'one', to), 'poll', polled(s), 'read', tried(lambda: s.recv(9)))
    s = new(1); s.connect(to); print('connected, named another: said', s.sendto(b'one', other), 'poll', polled(s), 'list', listed(s, port))
    s = new(); print('asked:', s.getsockopt(level, name), 'said', s.sendto(b'first', to), 'poll', polled(s))
    print('  looked at', listed(s, port)); print('  poll', polled(s), 'pending', pending(s), 'list', listed(s, port))
    s = new(); s.sendto(b'first', to); print('the next call hears it:', tried(lambda: s.recv(9)), 'poll', polled(s), 'again', tried(lambda: s.recv(9)))
    print('  still listed', listed(s, port), 'poll', polled(s))
    s = new(); s.sendto(b'first', to); print('the next send hears it:', tried(lambda: s.sendto(b'second', to)), 'poll', polled(s)); print('  listed', listed(s, port), listed(s, port))
    s = new(); s.sendto(b'first', to); print('asked for it:', errno.errorcode.get(pending(s)), 'poll', polled(s)); s.sendto(b'second', to)
    print('  one', listed(s, port)[:2], 'pending', pending(s), 'poll', polled(s)); print('  two', listed(s, port)[:2], 'pending', pending(s), 'poll', polled(s))
    s = new(); s.sendto(b'x' * 1500, to); print('long:', listed(s, port)[:3]); pending(s)
    s.sendto(b'abcdef', to); print('cut:', listed(s, port, 3)[:3]); pending(s)
    s.sendto(b'abcdef', to); print('no room beside:', listed(s, port, 9, 0)[:3]); pending(s)
    s.sendto(b'gone', to); s.setsockopt(level, name, 0); print('no longer asked: poll', polled(s), 'list', listed(s, port), 'pending', errno.errorcode.get(pending(s)), 'poll', polled(s))
    s = new(); s.sendto(b'first', to); e = select.epoll(); e.register(s, select.EPOLLIN | select.EPOLLET); print('epoll', [x[1] for x in e.poll(.2)], [x[1] for x in e.poll(.05)])
    pending(s); listed(s, port); s.sendto(b'again', to); print('  once more', [x[1] for x in e.poll(.2)])
    s = new(); t = new(0); s.sendto(b'heard', t.getsockname()); print('somebody there: poll', polled(s), 'got', tried(lambda: t.recv(9)), 'list', listed(s, port))
