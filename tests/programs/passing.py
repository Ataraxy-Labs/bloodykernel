# Bytes in a pipe or a pair between programs that do and do not wait for them, with one processor above all: nobody may sleep through his own
import os, socket, time, select, signal, threading, errno
def turn(n):
    r, w = os.pipe(); r2, w2 = os.pipe(); p = os.fork()
    if p == 0:
        for _ in range(n): os.write(w2, os.read(r, 1))
        os._exit(0)
    for _ in range(n): os.write(w, b'x'); assert os.read(r2, 1) == b'x'
    os.waitpid(p, 0); [os.close(x) for x in (r, w, r2, w2)]
t = time.time(); turn(3000); print('turns')
# one who sleeps over another pipe while this one is busy, and then over this one
a, b = os.pipe(); x, y = os.pipe(); p = os.fork()
if p == 0:
    os.close(b); n = len(os.read(a, 10)); os.write(y, b'%d' % n); k = 0
    while (s := os.read(a, 4096)): k += len(s)
    os.write(y, b' %d' % k); os._exit(0)
own = os.pipe()
for _ in range(5000): os.write(own[1], b'k' * 100); os.read(own[0], 100)
os.write(b, b'hey'); print('woken', os.read(x, 9))
for _ in range(2000): os.write(own[1], b'k'); os.write(b, b'zz'); os.read(own[0], 1)
os.close(b); print('all of it', os.read(x, 9)); os.waitpid(p, 0)
# only computes after the write: the other has to run all the same
for what in 'pipe', 'pair', 'epoll', 'poll', 'select':
    r, w = os.pipe() if what != 'pair' else [s.detach() for s in socket.socketpair()]; back, done = os.pipe(); p = os.fork()
    if p == 0:
        if what == 'epoll': e = select.epoll(); e.register(r, 1); e.poll()
        if what == 'poll': e = select.poll(); e.register(r, 1); e.poll()
        if what == 'select': select.select([r], [], [])
        os.read(r, 1); os.write(done, b'1'); os._exit(0)
    time.sleep(.05); os.set_blocking(back, False); os.write(w, b'x'); t = time.time(); n = 0; got = None
    while time.time() - t < 5:
        n += 1
        if n % 50 == 0:
            try: got = os.read(back, 1); break
            except BlockingIOError: pass
    print(what, 'while the other computes', got, time.time() - t < 2); os.waitpid(p, 0)
# a full pipe: who waits for room has it as soon as somebody reads
r, w = os.pipe(); p = os.fork()
if p == 0: os.close(r); n = sum(os.write(w, b'q' * 4096) for _ in range(64)); os._exit(n >> 12)
os.close(w); time.sleep(.05); k = 0
while (s := os.read(r, 1000)): k += len(s)
print('room', k, os.waitpid(p, 0)[1] >> 8)
# a signal and an alarm in the middle of it
hits = []; signal.signal(signal.SIGALRM, lambda *_: hits.append(1)); signal.setitimer(signal.ITIMER_REAL, .01, .01); t = time.time()
while time.time() - t < .5: os.write(own[1], b'k'); os.read(own[0], 1)
signal.setitimer(signal.ITIMER_REAL, 0); print('alarms', len(hits) >= 10)
# a thread that sleeps for a moment while this one only passes bytes
late = []
def naps():
    for _ in range(20): t = time.time(); time.sleep(.01); late.append(time.time() - t)
th = threading.Thread(target=naps); th.start()
while th.is_alive(): os.write(own[1], b'k'); os.read(own[0], 1)
print('naps', len(late), sorted(late)[10] < .1)
r, w = os.pipe(); os.close(r); signal.signal(signal.SIGPIPE, lambda *_: hits.append('pipe'))
try: os.write(w, b'x')
except OSError as e: print(errno.errorcode[e.errno], hits[-1])
