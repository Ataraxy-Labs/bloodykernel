# Packet sockets and the filters of sockets, in a network of its own: nothing outside it is touched.
import socket, struct, os, errno, ctypes, fcntl, mmap, select, time
L = ctypes.CDLL(None, use_errno=True)
def t(f, *a):
    try: r = f(*a); return 'ok' if r is None else r
    except OSError as e: return errno.errorcode[e.errno]
P, D, R = 17, socket.SOCK_DGRAM, socket.SOCK_RAW; ALL = socket.htons(3); SP = 263
def raw(typ=R, proto=ALL): return socket.socket(P, typ | socket.SOCK_NONBLOCK, proto)
def ll(proto, ix, mac=b'\0' * 6, fam=17, n=None): b = struct.pack('=H', fam) + struct.pack('!H', proto) + struct.pack('=iHBB', ix, 0, 0, 6) + mac.ljust(8, b'\0'); return b[:n] if n else b
def call(f, s, b): r = f(s.fileno(), b, len(b)); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def to(s, d, a): r = L.sendto(s.fileno(), d, len(d), 0, a, len(a)); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def got(s, n=2000):
    o = []
    while 1:
        try: o.append(s.recvfrom(n))
        except BlockingIOError: return o
        except OSError as e: o.append(errno.errorcode[e.errno]); 
        if len(o) > 9: return o
def up(on): s = socket.socket(); fcntl.ioctl(s, 0x8914, struct.pack('16sH14x', b'lo', on)); s.close()
print('own net', L.unshare(0x40000000)); lo = 1
a = raw(); print('down', call(L.bind, a, ll(3, lo)), t(a.recv, 9), t(a.recv, 9), to(a, b'\0' * 20, ll(0x800, lo))); up(1); print('up', to(a, b'\0' * 12 + b'\x08\0' + b'after up', ll(0x800, lo)), got(a)); up(0); print('down again', t(a.recv, 9), t(a.recv, 9)); up(1); a.close()
print('kinds', [t(lambda: raw(k, p).close()) for k in (D, R, 1, 4, 5) for p in (0, ALL)], t(lambda: socket.socket(P, 77, 0)))
a = raw(); print('names', a.getsockname(), [call(L.bind, a, x) for x in (ll(3, lo, n=19), ll(3, lo, fam=2), ll(3, 77), ll(3, 0), ll(3, lo), ll(0x800, lo), ll(0, lo), ll(3, lo))], a.getsockname())
z = ctypes.create_string_buffer(64); n = ctypes.c_uint(64); print(L.getsockname(a.fileno(), z, ctypes.byref(n)), n.value, z.raw[:20])
print('not for these', [t(f) for f in (lambda: a.listen(1), lambda: a.accept(), lambda: a.getpeername(), lambda: a.shutdown(2))], call(L.connect, a, ll(3, lo)))
f = b'\xff' * 6 + b'\x02\0\0\0\0\x01' + b'\x88\xb5' + b'hello'; ip = raw(R, socket.htons(0x800)); mine = raw(R, socket.htons(0x88b5)); nil = raw(R, 0); dg = raw(D)
print('sent', to(a, f, ll(0x1234, lo)), [t(a.send, x) for x in (f, b'x' * 13, b'x' * 14, b'x' * 65550, b'x' * 65551)])
for n, s in (('all', a), ('ip', ip), ('mine', mine), ('none', nil), ('dgram', dg)): print(n, [(len(x[0]), x[0][:20], x[1]) if len(x) == 2 else x for x in got(s, 70000)])
print('to whom', [to(nil, m + b'\0' * 6 + p + b'body', ll(0, lo)) for m, p in ((b'\0' * 6, b'\x88\xb5'), (b'\x02' * 6, b'\x88\xb5'), (b'\x01' + b'\0' * 5, b'\x88\xb5'), (b'\0' * 6, b'\0\x04'), (b'\0' * 6, b'\0\x04'))], [x[1] for x in got(a)], [x[1] for x in got(mine)])
print('dgram out', to(dg, b'data', ll(0x88b5, lo, b'\x02\1\1\1\1\1')), t(dg.send, b'nowhere'), to(dg, b'x', ll(3, 77)), to(dg, b'x', ll(3, lo, n=12)), to(dg, b'y' * 65537, ll(3, lo)), got(a), got(mine), [len(x) for x in got(dg)])
print('short read', to(nil, f, ll(3, lo)), a.recv(4), a.recv(4, socket.MSG_TRUNC), mine.recvmsg(5)[:3], t(a.recv, 4), t(a.recv, 9, 1), t(a.recv, 9, 0x100)); got(dg)
a.setsockopt(SP, 23, 1); a.setsockopt(SP, 8, 1); to(nil, f, ll(3, lo)); r = a.recvmsg(9, 200); print('no own way out, and more told', r[0], r[2], [(l, k, d) for l, k, d in r[1]], got(a)); a.setsockopt(SP, 23, 0); got(mine), got(dg)
def st(s, n=8): return struct.unpack('II', s.getsockopt(SP, 6, n))
print('counts', st(a), st(a), to(nil, f, ll(3, lo)), st(a)); got(a), got(mine)
def so(s, k, v, l=SP): return t(s.setsockopt, l, k, v)
print('options', [(k, so(a, k, 1), so(a, k, 2), so(a, k, b'\1'), so(a, k, 0), t(a.getsockopt, SP, k)) for k in (7, 8, 9, 12, 14, 17, 20, 23)], so(a, 99, 1), so(a, 1, 1, 6), so(dg, 15, 1), so(a, 12, 0x80000000 - 2 ** 32))
print('header length', [t(a.getsockopt, SP, 11)] + [L.getsockopt(a.fileno(), SP, 11, ctypes.byref(ctypes.c_int(v)), ctypes.byref(ctypes.c_uint(4))) for v in (0, 1, 3)])
mr = lambda ix, ty, l=6, m=b'\1\2\3\4\5\6': struct.pack('=iHH8s', ix, ty, l, m); print('groups', so(a, 1, mr(lo, 0)), so(a, 2, mr(lo, 0)), so(a, 2, mr(lo, 0)), so(a, 1, mr(77, 1)), so(a, 1, mr(lo, 1)), so(a, 1, b'x' * 15), so(a, 2, mr(lo, 1)))
v = raw(); so(v, 15, 1); print('extra header', to(v, b'\0' * 10 + f, ll(3, lo)), to(v, b'\0' * 9, ll(3, lo)), got(v)); v.close(); got(a), got(mine), got(dg)
q = lambda bs, bn, fs, fn: struct.pack('IIII', bs, bn, fs, fn); r = raw(R, socket.htons(0x88b5)); r.bind(('lo', 0x88b5)); r.setsockopt(SP, 10, 1)
print('rings refused', [so(r, 5, x) for x in (q(4096, 1, 32, 128), q(4095, 1, 2048, 1), q(4096, 1, 2056, 1), q(4096, 1, 2048, 1), q(4096, 1, 8192, 0), q(0, 1, 2048, 2), q(0, 0, 0, 1), q(0, 0, 0, 0), b'x' * 15)], t(mmap.mmap, r.fileno(), 8192))
print('ring', so(r, 5, q(4096, 2, 2048, 4)), so(r, 5, q(4096, 2, 2048, 4)), so(r, 12, 5), so(r, 10, 0), t(mmap.mmap, r.fileno(), 4096)); m = mmap.mmap(r.fileno(), 8192); po = select.poll(); po.register(r, 1)
print('quiet', po.poll(0), so(r, 5, q(0, 0, 0, 0)), [to(nil, f + b'%d' % i, ll(3, lo)) for i in range(6)], len(po.poll(0)))
for i in range(4): h = struct.unpack('=IIIHHIIHHI', m[i * 2048:i * 2048 + 32]); print(h[:5], abs(h[5] - time.time()) < 5, h[7:], m[i * 2048 + 32:i * 2048 + 52], m[i * 2048 + h[3]:i * 2048 + h[3] + h[2]])
print('lost', st(r)); m[0:4] = b'\0' * 4; to(nil, f + b'again', ll(3, lo)); print('given back', m[h[3]:h[3] + 24], struct.unpack('I', m[0:4]), t(r.recv, 9)); m.close(); print('ring gone', so(r, 5, q(0, 0, 0, 0)), len(po.poll(0))); r.close()
r = raw(D, socket.htons(0x88b5)); print('older layout', so(r, 5, q(4096, 1, 128, 32))); m = mmap.mmap(r.fileno(), 4096); to(nil, f + b'z' * 200, ll(3, lo)); h = struct.unpack('=QIIHHII', m[:28]); print(h[:5], m[h[3]:h[3] + h[2]]); m.close(); r.close(); got(a), got(mine), got(dg)
# filters
def prog(*c): b = ctypes.create_string_buffer(b''.join(struct.pack('HBBI', *x) for x in c)); keep.append(b); return struct.pack('HxxxxxxP', len(c), ctypes.addressof(b))
keep = []; ret = lambda n: (6, 0, 0, n); F = lambda s, *c: so(s, 26, prog(*c), 1)
print('filters taken', F(a, ret(0)), F(a), F(a, (0x20, 0, 0, 0)), F(a, (5, 0, 0, 1), ret(1)), F(a, (0x34, 0, 0, 0), ret(1)), F(a, (0x60, 0, 0, 0), ret(1)), F(a, (2, 0, 0, 0), (0x60, 0, 0, 0), ret(1)), F(a, (0x15, 0, 1, 5), ret(1)), F(a, (0x15, 1, 0, 5), ret(1), ret(1)), F(a, (0x20, 0, 0, 0xfffff000), ret(1)), F(a, (0x20, 0, 0, 0xfffff001), ret(1)), F(a, (0x99, 0, 0, 0), ret(1)), F(a, (0x64, 0, 0, 32), ret(1)), F(a, (0x0e, 0, 0, 0)), so(a, 26, b'x' * 8, 1))
def see(s, *c): F(s, *c); to(nil, f, ll(3, lo)); r = [x[0] for x in got(s)]; got(mine), got(dg); return r
print('by kind', see(a, (0x28, 0, 0, 12), (0x15, 0, 1, 0x88b5), ret(99), ret(0)), see(a, (0x28, 0, 0, 12), (0x15, 0, 1, 0x800), ret(99), ret(0)), see(a, ret(6)), see(a, (0x80, 0, 0, 0), (0x16, 0, 0, 0)), see(a, (0x20, 0, 0, 0xfffff004), (0x15, 0, 1, 4), ret(3), ret(0)), see(a, (0x30, 0, 0, 0xfff00000), (0x15, 0, 1, 104), ret(5), ret(0)), see(a, (0x20, 0, 0, 500), ret(9)), see(a, (0xb1, 0, 0, 14), (0x40, 0, 0, 0), ret(9)))
u, w = socket.socketpair(socket.AF_UNIX, D); w.setblocking(False); print('unix', F(w, (0x30, 0, 0, 0), (0x15, 0, 1, 65), ret(2), ret(0)), u.send(b'ABC'), t(w.recv, 9), u.send(b'BBC'), t(w.recv, 9), so(w, 27, 0, 1), so(w, 27, 0, 1), u.send(b'BBC'), t(w.recv, 9), so(w, 44, 1, 1), F(w, ret(0)), so(w, 27, 0, 1), so(w, 44, 0, 1))
x = socket.socket(socket.AF_INET, D | socket.SOCK_NONBLOCK); x.bind(('127.0.0.1', 0)); y = socket.socket(socket.AF_INET, D); print('udp', F(x, (0x30, 0, 0, 8), (0x15, 0, 1, 65), ret(10), ret(0)), y.sendto(b'ABC', x.getsockname()), t(x.recv, 9), y.sendto(b'BBC', x.getsockname()), t(x.recv, 9))
print(open('/proc/net/packet').read().splitlines()[0], len(open('/proc/net/packet').readlines()), t(socket.socketpair, P, R, 0))
import sys; sys.stdout.flush(); p = os.fork()
if p == 0: os.setresuid(1000, 1000, 1000); os.write(1, ('a user %s %s\n' % (t(lambda: raw()), t(lambda: raw(1)))).encode()); os._exit(0)
os.waitpid(p, 0)
