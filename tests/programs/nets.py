# networks joined by devices, asked for over netlink as `ip`, iptables and Docker do; every step in networks of its own
import os, socket, struct, ctypes, errno, threading
C = ctypes.CDLL(None, use_errno=True)
NEWNET = 0x40000000
def err(e): return errno.errorcode.get(e, str(e)) if e else 'ok'
def al(b): return b + b'\0' * (-len(b) % 4)
def at(k, v):
    if isinstance(v, int): v = struct.pack('I', v)
    if isinstance(v, str): v = v.encode() + b'\0'
    return al(struct.pack('HH', len(v) + 4, k) + v)
def attrs(b):
    o = {}
    while len(b) >= 4:
        n, k = struct.unpack_from('HH', b)
        if n < 4: break
        o[k & 0x3fff] = b[4:n]; b = b[n + 3 & ~3:]
    return o
class NL:
    def __init__(s, proto=0): s.s = socket.socket(16, 3, proto); s.s.bind((0, 0)); s.q = 0
    def ask(s, kind, body, flags=0):
        s.q += 1; s.s.send(struct.pack('IHHII', 16 + len(body), kind, 5 | flags, s.q, 0) + body); out = []
        while True:
            b = s.s.recv(1 << 18)
            while len(b) >= 16:
                n, k, f, q, _ = struct.unpack_from('IHHII', b); m = b[16:n]; b = b[n + 3 & ~3:]
                if k == 2: return -struct.unpack_from('i', m)[0], out
                if k == 3: return 0, out
                out.append((k, m))
    def link(s, name=None, ix=0, flags=0, change=0, more=b'', kind=16, nl=0): return err(s.ask(kind, struct.pack('BxHiII', 0, 0, ix, flags, change) + (at(3, name) if name else b'') + more, nl)[0])
    def new(s, name, what, data=b'', more=b''): return s.link(name, more=more + at(18, at(1, what) + (at(2, data) if data else b'')), nl=0x600)
    def ix(s, name): return socket.if_nametoindex(name)
    def up(s, name): return s.link(ix=s.ix(name), flags=1, change=1)
    def down(s, name): return s.link(ix=s.ix(name), flags=0, change=1)
    def addr(s, name, ip, n, kind=20): return err(s.ask(kind, struct.pack('BBBBI', 2, n, 0, 0, s.ix(name)) + at(2, socket.inet_aton(ip)) + at(1, socket.inet_aton(ip)), 0x600 if kind == 20 else 0)[0])
    def way(s, dst, n, gw=None, dev=None, kind=24): return err(s.ask(kind, struct.pack('BBBBBBBBI', 2, n, 0, 0, 254, 3, 0 if gw else 253, 1, 0) + (at(1, socket.inet_aton(dst)) if n else b'') + (at(5, socket.inet_aton(gw)) if gw else b'') + (at(4, s.ix(dev)) if dev else b''), 0x600 if kind == 24 else 0)[0])
    def links(s):  # Linux looks once a second whether a device can pass something
        import time; time.sleep(1.3); return [x for x in s.links_now() if x[5] not in ('sit', 'ipip', 'ip6tnl', 'gre', 'gretap', 'erspan', 'vti', 'vti6', 'ip6gre')]
    def links_now(s):
        o = []
        for k, m in s.ask(18, struct.pack('BxHiII', 0, 0, 0, 0, 0), 0x300)[1]:
            a = attrs(m[16:]); o.append((a[3][:-1].decode(), hex(struct.unpack_from('I', m, 8)[0]), a[16][0], struct.unpack('I', a[4])[0], 'port' if 10 in a else '', attrs(a[18])[1].rstrip(b'\0').decode() if 18 in a and 1 in attrs(a[18]) else ''))
        return sorted(o)
    def ways(s):
        o = []
        for k, m in s.ask(26, struct.pack('BBBBBBBBI', 2, 0, 0, 0, 0, 0, 0, 0, 0), 0x300)[1]:
            a = attrs(m[12:])
            if m[4] == 254: o.append((socket.inet_ntoa(a[1]) if 1 in a else 'default', m[1], socket.inet_ntoa(a[5]) if 5 in a else '', socket.inet_ntoa(a[7]) if 7 in a else '', m[5], m[6], socket.if_indextoname(struct.unpack('I', a[4])[0])))
        return sorted(o)
nets = []
def net():  # a new network; the descriptor stays, this thread goes on in it
    if C.unshare(NEWNET): raise OSError(ctypes.get_errno(), 'unshare')
    nets.append(os.open('/proc/thread-self/ns/net', os.O_RDONLY)); return len(nets) - 1
def go(i):
    if C.setns(nets[i], NEWNET): raise OSError(ctypes.get_errno(), 'setns')
def serve(i, ip, port, kind=1):  # answers once with whom it sees
    go(i); s = socket.socket(2, kind); s.setsockopt(1, 2, 1); s.setsockopt(1, 15, 1); s.bind((ip, port))
    if kind == 1: s.listen(5)
    def run():
        if kind == 1:
            c, a = s.accept(); c.sendall(('sees %s at %s' % (a[0], c.getsockname()[0])).encode()); c.close()
        else: d, a = s.recvfrom(99); s.sendto(d + b' from ' + a[0].encode(), a)
        s.close()
    t = threading.Thread(target=run, daemon=True); t.start(); last[:] = [t]; return t
last = [] # who was answered waits until the server has closed: a new one listens on the same port, and the next caller could still land with the old
def ask(i, ip, port):
    go(i); s = socket.socket(); s.settimeout(3)
    try: s.connect((ip, port)); r = s.recv(99).decode(), s.getsockname()[0], s.getpeername(); last[0].join(3)
    except OSError as e: r = err(e.errno)
    s.close(); return r
def say(i, ip, port):
    go(i); s = socket.socket(2, 2); s.settimeout(3)
    try: s.sendto(b'word', (ip, port)); d, a = s.recvfrom(99); r = d.decode(), a; last[0].join(3)
    except OSError as e: r = err(e.errno)
    s.close(); return r
def test(f):
    try: print(f.__name__, f())
    except Exception as e: print(f.__name__, 'raised', repr(e))

def pair():
    a = net(); n = NL(); o = [n.up('lo'), n.new('v0', 'veth', at(1, bytes(16) + at(3, 'v1'))), n.links(), n.new('v0', 'veth'), n.up('v0'), n.links(), n.up('v1'), n.links()]
    b = net(); m = NL(); m.up('lo'); go(a)
    o += [n.link(ix=n.ix('v1'), more=at(28, nets[b])), n.links()]
    o += [n.addr('v0', '10.1.0.1', 24), n.addr('v0', '10.1.0.1', 24), n.ways(), n.down('v0'), n.ways(), n.up('v0'), n.ways()]
    go(b); o += [m.links(), m.addr('v1', '10.1.0.2', 24), m.up('v1'), m.links(), m.ways()]
    serve(b, '0.0.0.0', 80); o += [ask(a, '10.1.0.2', 80), ask(a, '10.1.0.2', 81), ask(a, '10.9.0.1', 80), ask(a, '10.1.0.1', 80)]
    serve(b, '0.0.0.0', 53, 2); o += [say(a, '10.1.0.2', 53)]
    serve(a, '10.1.0.1', 80); o += [ask(b, '10.1.0.1', 80), ask(b, '127.0.0.1', 80)]
    go(a); o += [n.addr('v0', '10.1.0.1', 24, 21), n.addr('v0', '10.1.0.1', 24, 21), n.ways(), n.link('v0', kind=17), n.links()]
    go(b); o += [m.links(), m.link('no', kind=17), m.link('lo', kind=17), m.new('x', 'nothing')]
    return o
def bridge():
    h = net(); n = NL(); n.up('lo'); o = [n.new('br0', 'bridge'), n.up('br0'), n.links(), n.addr('br0', '10.2.0.1', 16)]; k = []
    for i in (2, 3):
        c = net(); m = NL(); m.up('lo'); go(h)
        o += [n.new('h%d' % i, 'veth', at(1, bytes(16) + at(3, 'c%d' % i))), n.link(ix=n.ix('c%d' % i), more=at(28, nets[c])), n.link(ix=n.ix('h%d' % i), more=at(10, n.ix('br0'))), n.up('h%d' % i)]
        go(c); o += [m.link('eth0', ix=m.ix('c%d' % i)), m.addr('eth0', '10.2.0.%d' % i, 16), m.up('eth0'), m.way('0.0.0.0', 0, '10.2.0.1'), m.way('0.0.0.0', 0, '10.2.0.1'), m.way('1.2.3.0', 24, '9.9.9.9'), m.ways()]; k.append(c)
    go(h); o += [n.links(), n.ways()]
    serve(k[1], '0.0.0.0', 80); o += [ask(k[0], '10.2.0.3', 80)]
    serve(k[0], '0.0.0.0', 80); o += [ask(h, '10.2.0.2', 80)]
    serve(h, '0.0.0.0', 80); o += [ask(k[0], '10.2.0.1', 80)]
    go(k[0]); m = NL(); o += [m.way('0.0.0.0', 0, kind=25), m.way('0.0.0.0', 0, '10.2.0.1', kind=25), m.way('0.0.0.0', 0, '10.2.0.1', kind=25), m.ways(), ask(k[0], '10.7.0.1', 80)]
    go(h); o += [n.link(ix=n.ix('h2'), more=at(10, 0)), n.links()]
    return o

# ---- rules
def be(v): return struct.pack('>I', v)
def nest(k, v): return at(k | 0x8000, v)
def ex(name, *a): return nest(1, at(1, name) + nest(2, b''.join(a)))
def verdict(code, to=None): return ex('immediate', at(1, be(0)), nest(2, nest(2, at(1, be(code & 0xffffffff)) + (at(2, to) if to else b''))))
def cmp_(v, op=0): return ex('cmp', at(1, be(1)), at(2, be(op)), nest(3, at(1, v)))
def field(base, off, n): return ex('payload', at(1, be(1)), at(2, be(base)), at(3, be(off)), at(4, be(n)))
def meta(k): return ex('meta', at(2, be(k)), at(1, be(1)))
def dport(p): return meta(16) + cmp_(b'\x06') + field(2, 2, 2) + cmp_(struct.pack('>H', p))
def daddr(ip): return field(1, 16, 4) + cmp_(socket.inet_aton(ip))
def value(r, v): return ex('immediate', at(1, be(r)), nest(2, at(1, v)))
def dnat(ip, p): return value(1, socket.inet_aton(ip)) + value(2, struct.pack('>H', p)) + ex('nat', at(1, be(1)), at(2, be(2)), at(3, be(1)), at(5, be(2)))
class NF:
    def __init__(s): s.s = socket.socket(16, 3, 12); s.s.bind((0, 0)); s.s.settimeout(1)
    def msg(s, kind, body, flags, q, res=0): return al(struct.pack('IHHII', 20 + len(body), kind, 5 | flags, q, 0) + struct.pack('>BBH', 2, 0, res) + body)
    def do(s, *all):  # everything or nothing
        b = s.msg(16, b'', 0, 0, 10).replace(b'\5\0', b'\1\0', 1)
        for i, (k, body, fl) in enumerate(all): b += s.msg(0xa00 | k, body, fl, i + 1)
        b += s.msg(17, b'', 0, 99, 10).replace(b'\5\0', b'\1\0', 1); s.s.send(b); o = []
        while len(o) < len(all):
            try: r = s.s.recv(1 << 16)
            except OSError: break
            while len(r) >= 20: n, k, f, q, _, e = struct.unpack_from('IHHIIi', r); o.append(err(-e)); r = r[n + 3 & ~3:]
        return o
    def dump(s, kind, body=b''):
        s.s.send(s.msg(0xa00 | kind, body, 0x300, 7)); o = []
        while True:
            b = s.s.recv(1 << 18)
            while len(b) >= 16:
                n, k, f, q, _ = struct.unpack_from('IHHII', b)
                if k == 3: return o
                if k == 2: return [err(-struct.unpack_from('i', b, 16)[0])]
                o.append(attrs(b[20:n])); b = b[n + 3 & ~3:]
def table(t): return (0, at(1, t), 0x400)
def chain(t, c, hook=None, prio=0, typ='filter', policy=1): return (3, at(1, t) + at(3, c) + ((nest(4, at(1, be(hook)) + at(2, be(prio & 0xffffffff))) + at(5, be(policy)) + at(7, typ)) if hook is not None else b''), 0x400)
def rule(t, c, does, fl=0xc00): return (6, at(1, t) + at(2, c) + nest(4, does), fl)
def names(d, k): return [x[k].rstrip(b'\0').decode() if isinstance(x, dict) else x for x in d]
def rules():
    h = net(); n = NL(); n.up('lo'); f = NF()
    o = [f.do(table('t'), chain('t', 'out', 3), chain('t', 'mine')), f.do(rule('t', 'out', dport(81) + verdict(-3, 'mine')), rule('t', 'mine', ex('reject', at(1, be(0)), at(2, b'\3')))), f.do(rule('t', 'none', b'')), f.do(rule('t', 'out', verdict(-3, 'none')))]
    o += [f.do(table('u'), rule('t', 'none', b'')), names(f.dump(1), 1), names(f.dump(4), 3), [(x[2], [attrs(e).get(1) for e in [b'']]) for x in f.dump(7)], len(f.dump(7, at(1, 't') + at(2, 'mine')))]
    serve(h, '127.0.0.1', 80); o += [ask(h, '127.0.0.1', 80), ask(h, '127.0.0.1', 81), ask(h, '127.0.0.1', 82)]
    o += [f.do((5, at(1, 't') + at(3, 'mine'), 0)), f.do((3, at(1, 't') + at(3, 'mine'), 0x600)), f.do(rule('t', 'out', ex('nosuchthing')))]
    return o
def turned():
    h = net(); n = NL(); n.up('lo'); c = []
    try: open('/proc/sys/net/ipv4/ip_forward', 'w').write('1')
    except OSError as e: print('no forwarding', err(e.errno))
    for i in (4, 5):
        k = net(); m = NL(); m.up('lo'); go(h); n.new('h%d' % i, 'veth', at(1, bytes(16) + at(3, 'c%d' % i))); n.link(ix=n.ix('c%d' % i), more=at(28, nets[k])); n.addr('h%d' % i, '10.%d.0.1' % i, 24); n.up('h%d' % i)
        go(k); m.addr('c%d' % i, '10.%d.0.2' % i, 24); m.up('c%d' % i); m.way('0.0.0.0', 0, '10.%d.0.1' % i); c.append(k)
    serve(c[1], '0.0.0.0', 80); o = [open('/proc/sys/net/ipv4/ip_forward').read(), ask(c[0], '10.5.0.2', 80)]
    go(h); f = NF(); o += [f.do(table('n'), chain('n', 'pre', 0, -100, 'nat'), chain('n', 'out', 3, -100, 'nat'), chain('n', 'post', 4, 100, 'nat'), rule('n', 'pre', daddr('10.4.0.1') + dport(8080) + dnat('10.5.0.2', 80)), rule('n', 'out', daddr('10.4.0.1') + dport(8080) + dnat('10.5.0.2', 80)))]
    serve(c[1], '0.0.0.0', 80); o += [ask(c[0], '10.4.0.1', 8080)]
    serve(c[1], '0.0.0.0', 80); o += [ask(h, '10.4.0.1', 8080)]
    go(h); o += [f.do(rule('n', 'post', meta(7) + cmp_(b'h5' + bytes(14)) + ex('masq')))]
    serve(c[1], '0.0.0.0', 80); o += [ask(c[0], '10.4.0.1', 8080)]
    serve(c[1], '0.0.0.0', 80); o += [ask(c[0], '10.5.0.2', 80)]
    serve(c[1], '0.0.0.0', 53, 2); o += [say(c[0], '10.5.0.2', 53)]
    go(h); o += [f.do(table('w'), chain('w', 'fwd', 2), rule('w', 'fwd', daddr('10.5.0.2') + ex('reject', at(1, be(0)), at(2, b'\3'))))]
    o += [ask(c[0], '10.5.0.2', 80), say(c[0], '10.5.0.2', 53)]
    serve(c[1], '0.0.0.0', 80); o += [ask(h, '10.5.0.2', 80)]
    go(h); o += [f.do((2, at(1, 'w'), 0), (2, at(1, 'n'), 0)), names(f.dump(1), 1)]
    return o
def ended():  # a network nobody is in takes its devices along
    h = net(); n = NL(); pid = os.fork()
    if pid == 0: C.unshare(NEWNET); signal_ready = os.write(W[1], b'x'); os.read(R[0], 1); os._exit(0)
    os.read(W[0], 1); n.new('a0', 'veth', at(1, bytes(16) + at(3, 'a1'))); o = [n.link(ix=n.ix('a1'), more=at(19, pid)), [x[0] for x in n.links()]]
    os.write(R[1], b'x'); os.waitpid(pid, 0)
    import time
    for _ in range(40):
        l = [x[0] for x in n.links()]
        if 'a0' not in l: break
        time.sleep(.05)
    return o + [l]
import warnings; warnings.simplefilter('ignore')
R = os.pipe(); W = os.pipe()
for t in (pair, bridge, rules, turned, ended): test(t)
