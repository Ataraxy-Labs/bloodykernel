# The first bytes go with the connect (MSG_FASTOPEN), as netty and others do when they are told to be quick
import errno, os, select, socket as S, struct, threading, time
os.path.exists('/bin/busybox') and os.system('/bin/busybox ifconfig lo 127.0.0.1 up')
FAST = 0x20000000
def t(f, *a):
    try: r = f(*a); return 'ok' if r is None else r
    except OSError as e: return errno.errorcode.get(e.errno, type(e).__name__)
def listener(fam=2, back=5): l = S.socket(fam); l.bind(('127.0.0.1' if fam == 2 else '::1', 0)); l.listen(back); l.settimeout(20); return l
def closed(): l = listener(); a = l.getsockname(); l.close(); return a
def new(fam=2, nb=False): s = S.socket(fam); s.settimeout(20 if not nb else 0); nb or s.setblocking(True); return s
def heard(l):
    a, who = l.accept(); a.settimeout(1); r = t(a.recv, 99); return r, t(a.send, b'back'), a
for fam in 2, 10:
    l = listener(fam); s = new(fam); r = t(s.sendto, b'first', FAST, l.getsockname()); h = heard(l); print('waiting', r, h[:2], s.recv(9), 'then', t(s.send, b'more'), h[2].recv(9), 'again', t(s.sendto, b'x', FAST, l.getsockname()), t(s.connect, l.getsockname()), s.getpeername() == l.getsockname(), flush=True)
    l = listener(fam); s = new(fam, True); r = t(s.sendto, b'first', FAST, l.getsockname()); w = bool(select.select([], [s], [], 20)[1]); h = heard(l); print('not waiting', r, 'writable', w, 'error', s.getsockopt(1, 4), h[:2], 'then', t(s.send, b'more'), h[2].recv(9), flush=True)
l = listener(); s = new(); r = t(s.sendmsg, [b'in ', b'pieces'], [], FAST, l.getsockname()); print('sendmsg', r, heard(l)[:2])
l = listener(); s = new(); r = t(s.sendto, b'', FAST, l.getsockname()); print('nothing to send', r, t(s.getpeername) == l.getsockname(), flush=True)
big = b'z' * 3000000; l = listener(); s = new(); got = []
def eat():
    a = l.accept()[0]; n = 0
    while d := a.recv(65536): n += len(d)
    got.append(n)
x = threading.Thread(target=eat); x.start(); r = t(s.sendto, big, FAST, l.getsockname()); s.close(); x.join(); print('much', r, got, flush=True)
a = closed(); s = new(); print('nobody there', t(s.sendto, b'x', FAST, a), t(s.sendto, b'x', FAST, a), t(s.send, b'x')); s = new(nb=True); print('  not waiting', t(s.sendto, b'x', FAST, a), bool(select.select([], [s], [], 20)[1]), errno.errorcode.get(s.getsockopt(1, 4)), flush=True)
l = listener(); print('no address', t(new().send, b'x', FAST), 'none', t(new().sendto, b'x', FAST, ('', 0)))
print('without the flag', t(new().sendto, b'x', S.MSG_NOSIGNAL, l.getsockname()), t(new().send, b'x'), flush=True)
u = S.socket(2, 2); u.bind(('127.0.0.1', 0)); v = S.socket(2, 2); print('udp', t(v.sendto, b'x', FAST, u.getsockname()), u.recv(9))
os.path.exists('/tmp/l') and os.unlink('/tmp/l'); q = S.socket(1); q.bind('/tmp/l'); q.listen(); print('unix', t(S.socket(1).sendto, b'x', FAST, '/tmp/l'), flush=True)
l = listener(back=0); c = new(); c.connect(l.getsockname()); s = new(nb=True); print('a full queue', t(s.sendto, b'x', FAST, l.getsockname()), t(s.sendto, b'x', FAST, l.getsockname()), t(s.send, b'x'), bool(select.select([], [s], [], 0)[1]), flush=True)
