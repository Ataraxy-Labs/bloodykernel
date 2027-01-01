# with another machine (peer.py): word from it that something did not arrive (ICMP). Which sockets hear it, as what error, and the list of errors (IP_RECVERR)
import ctypes, errno, fcntl, os, select, socket, struct, time
C = ctypes.CDLL(None, use_errno=True)
if not os.path.exists('/sys/class/net/eth0'): # a Linux whose card is a module, in /nm
    for m in 'failover', 'net_failover', 'virtio_net':
        f = os.open('/nm/%s.ko' % m, os.O_RDONLY)
        if C.syscall(313, f, b'', 0): print('module', m, os.strerror(ctypes.get_errno()))
    time.sleep(.5)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        ad = lambda a: struct.pack('HH4s8x', 2, 0, socket.inet_aton(a))
        for c, v in (0x8916, ad('10.0.2.15')), (0x891c, ad('255.255.255.0')), (0x8914, struct.pack('H14x', 0x43)): fcntl.ioctl(s, c, struct.pack('16s', b'eth0') + v + b'\0' * 8)
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s: fcntl.ioctl(s, 0x8914, struct.pack('16sH14x', b'lo', 0x49)) # up
Q = 0x2000; H = '10.0.2.2'
def tried(f):
    try: return f()
    except OSError as e: return errno.errorcode.get(e.errno, e.errno)
def polled(s, n=300):
    p = select.poll(); p.register(s, 1); r = p.poll(n); return r[0][1] if r else 0
def listed(s, n=2000, room=512):
    r = tried(lambda: s.recvmsg(n, room, Q))
    if isinstance(r, str): return r
    d, side, flags, who = r
    return len(d), d[:6], hex(flags), who, [(l, k, len(b), errno.errorcode.get(struct.unpack('I', b[:4])[0]), *struct.unpack('BBBBII', b[4:16]), b[16:].hex()) if len(b) >= 16 else (l, k, len(b)) for l, k, b in side]
def new(on=1, to=None, fam=socket.AF_INET):
    s = socket.socket(fam, socket.SOCK_DGRAM); s.setblocking(False)
    if on: s.setsockopt(0, 11, 1)
    if to: s.connect((H, to))
    return s
s = new(); s.sendto(b'hello', (H, 4000)); print('there', polled(s, 2000), tried(lambda: s.recvfrom(99)))
for port in [*range(1000, 1016), 1103, 2000, 3000]:
    a = new(0, port); a.send(b'plain'); b = new(0); b.sendto(b'plain', (H, port)); c = new(); c.sendto(b'asked', (H, port)); d = new(1, port); d.send(b'asked')
    print(port, 'connected', polled(a), tried(lambda: a.recv(9)), 'not', polled(b, 50), tried(lambda: b.recv(9)), 'asked', polled(c), listed(c), polled(c, 0), 'both', polled(d), d.getsockopt(1, 4), listed(d))
s = new(); s.sendto(b'one', (H, 1003)); polled(s); print('the next send hears it', tried(lambda: s.sendto(b'two', (H, 2000)))); s.sendto(b'two', (H, 2000)); time.sleep(.2)
print('two of them', polled(s), 'pending', errno.errorcode.get(s.getsockopt(1, 4)), listed(s)[:2], 'then', errno.errorcode.get(s.getsockopt(1, 4)), polled(s, 0), listed(s)[:2], listed(s), polled(s, 0))
s = new(); s.sendto(b'x' * 1400, (H, 1003)); print('long', polled(s), listed(s)[:3]); s.sendto(b'abcdef', (H, 1003)); print('cut', polled(s), listed(s, 3)[:3]); s.sendto(b'abcdef', (H, 1003)); print('no room', polled(s), listed(s, 9, 0))
s.sendto(b'gone', (H, 1003)); polled(s); s.setsockopt(0, 11, 0); print('no longer asked', s.getsockopt(0, 11), polled(s, 0), listed(s), errno.errorcode.get(s.getsockopt(1, 4)), polled(s, 0))
s = new(); s.sendto(b'x', (H, 4000)); s.sendto(b'y', (H, 1003)); time.sleep(.2); print('beside a message', polled(s), tried(lambda: s.recv(9)), tried(lambda: s.recv(9)), listed(s)[:2])
e = select.epoll(); s = new(); e.register(s, select.EPOLLIN | select.EPOLLET); s.sendto(b'x', (H, 1003)); print('epoll', [x[1] for x in e.poll(.5)], [x[1] for x in e.poll(.05)]); listed(s)
s = new(); t = new(0); s.bind(('', 0)); t.bind(('', 0)); s.sendto(b'x', (H, 1003)); print('only who sent it', polled(s), polled(t, 50))
s = new(); s.setsockopt(0, 11, 0); s.setsockopt(0, 11, 1); s.setsockopt(0, 2, 1); s.sendto(b'x', (H, 2000)); print('its way', polled(s), listed(s))
for port in 1000, 1001, 1002, 1003, 1009, 1013, 2000:
    c = socket.socket(); c.settimeout(.6); print('tcp', port, tried(lambda: c.connect((H, port))))
s = new(0, 1003); s.setblocking(True); s.settimeout(None); s.send(b'x'); print('who waits is woken', tried(lambda: s.recv(9)))
s = new(1); s.setblocking(True); s.sendto(b'x', (H, 2000)); print('also by what may pass', tried(lambda: s.recv(9)), listed(s)[:2])
s = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM); s.setsockopt(41, 26, 0); s.setsockopt(0, 11, 1); s.setblocking(False); s.sendto(b'six', ('::ffff:' + H, 1003)); print('from IPv6', polled(s), listed(s))
s = new(); s.sendto(b'x', (H, 1003)); polled(s); print('by recvfrom', tried(lambda: s.recvfrom(9, Q)), polled(s, 0))
N = '10.0.2.77'; a = new(0); a.connect((N, 9)); a.send(b'x'); b = new(); b.sendto(b'x', (N, 9)); print('nobody has that address: asked', polled(b, 6000), listed(b), 'connected', polled(a, 100), tried(lambda: a.recv(9)))
for n in 20, 108, 500, 520, 527, 528, 529, 530, 548, 600, 1000, 1400:
    s = new(); s.sendto(bytes(range(200)) * 7, (H, 5000 + n)); print('quoted', n, polled(s), listed(s)[:1])
s = new(); s.sendto(b'z' * 1450, (H, 1204)); print('too long for the way', polled(s), listed(s)[2:])
