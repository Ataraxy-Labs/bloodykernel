# A listener's queue is full: who comes then waits outside until there is room, is refused when the listener goes, and hears nothing before
import errno, os, select, signal, socket as S, struct, threading, time
os.path.exists('/bin/busybox') and os.system('/bin/busybox ifconfig lo 127.0.0.1 up')
def listener(back, fam=S.AF_INET): s = S.socket(fam); s.bind(('127.0.0.1' if fam == S.AF_INET else '::1', 0)); s.listen(back); s.settimeout(100); return s
def knock(l): c = S.socket(l.family); c.setblocking(False); e = c.connect_ex(l.getsockname()); return c, errno.errorcode.get(e, e)
def able(c, wait=0): return bool(select.select([], [c], [], wait)[1])
def err(f, *a):
    try: r = f(*a); return 'ok' if r is None else r
    except OSError as e: return errno.errorcode.get(e.errno, type(e).__name__)
for fam in S.AF_INET, S.AF_INET6:
    for back in 0, 1, 3:
        l = listener(back, fam); c = [knock(l) for _ in range(back + 4)]; print('room for', back, 'answers', {x[1] for x in c}, 'inside', [able(x[0]) for x in c], flush=True)
        o = c[-1][0]; print('  outside: error', o.getsockopt(1, 4), 'again', err(o.connect, l.getsockname()), 'send', err(o.send, b'x'), 'name of the other end', err(o.getpeername), 'state', o.getsockopt(6, 11, 1)[0], 'port', o.getsockname()[1] > 0, flush=True)
        # each that is let in makes room for one more, and nobody is lost or mixed up. Who is in speaks first: Linux may have let him in without a note of it (SYN cookies)
        out = {x[0].getsockname()[1]: x[0] for x in c}; inside = {}; told = set(); done = set(); end = time.monotonic() + 150
        while len(done) < len(c) and time.monotonic() < end:
            can, may, _ = select.select([l] + [x for x in out.values() if x in told], [x for x in out.values() if x not in told], [], 1)
            for x in may: x.send(b'%d' % x.getsockname()[1]); told.add(x)
            if l in can: a, who = l.accept(); a.settimeout(100); assert a.recv(9) == b'%d' % who[1] and a.getsockname() == l.getsockname() and out[who[1]].getpeername() == l.getsockname(); a.sendall(b'to %d' % who[1]); inside[who[1]] = a
            for x in can:
                if x is not l and x not in done: assert x.recv(20) == b'to %d' % x.getsockname()[1]; done.add(x)
        print('  all came in', len(done), 'as many as were taken', len(inside), 'error', {x[0].getsockopt(1, 4) for x in c}, flush=True)
print('the listener goes')
for how in 'close', 'shutdown':
    l = listener(0); c = [knock(l)[0] for _ in range(3)]; time.sleep(.3)
    if how == 'close': l.close()
    else: l.shutdown(S.SHUT_RDWR)
    p = select.poll(); p.register(c[2], 4); p.poll(100000); print(' ', how, 'who was outside hears', errno.errorcode.get(c[2].getsockopt(1, 4), 0), errno.errorcode.get(c[1].getsockopt(1, 4) if able(c[1], 100) else 0, 'nothing'), flush=True)
print('who is outside leaves'); l = listener(0); c = [knock(l)[0] for _ in range(4)]; c[1].close(); c[2].close(); a = l.accept(); able(c[3], 100); b, who = l.accept(); l.settimeout(.5); print('  the one who stayed comes in', who[1] == c[3].getsockname()[1], 'and nobody else', err(l.accept), flush=True)
print('a longer queue'); l = listener(0); c = [knock(l)[0] for _ in range(4)]; l.listen(5); print('  lets them in', [able(x, 100) for x in c], flush=True)
print('who can wait'); l = listener(0); c = knock(l)[0]; done = []
def come(i): s = S.socket(); s.connect(l.getsockname()); done.append(i); s.sendall(b'%d' % i); s.close()
T = [threading.Thread(target=come, args=(i,)) for i in range(3)]; [x.start() for x in T]; time.sleep(1); print('  come in at once', len(done)); l.accept(); got = []
for _ in range(3): a = l.accept()[0]; a.settimeout(100); got.append(int(a.recv(9)))
[x.join() for x in T]; print('  after room was made', sorted(got), flush=True)
l = listener(0); c = knock(l)[0]; s = S.socket(); s.setsockopt(1, 21, struct.pack('qq', 1, 0)); t0 = time.monotonic(); r = err(s.connect, l.getsockname()); print('with a limit of one second', r, time.monotonic() - t0 > .9, 'then', able(s), flush=True); l.accept(); print('  and later it is in', able(s, 100), s.getsockopt(1, 4))
l = listener(0); c = knock(l)[0]; signal.signal(signal.SIGALRM, lambda *a: 1 / 0); signal.setitimer(signal.ITIMER_REAL, .5); s = S.socket()
try: s.connect(l.getsockname()); print('came in')
except ZeroDivisionError: print('a signal ends the wait')
