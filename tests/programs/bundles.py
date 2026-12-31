# A pipe is told by fcntl, long after it was made, to keep every write for itself (O_DIRECT), and later no longer
import fcntl, os, select
D = 0x4000
def new(): r, w = os.pipe(); os.set_blocking(r, False); os.set_blocking(w, False); return r, w
def turn(w, on): f = fcntl.fcntl(w, fcntl.F_GETFL); fcntl.fcntl(w, fcntl.F_SETFL, f | D if on else f & ~D); return bool(fcntl.fcntl(w, fcntl.F_GETFL) & D)
def reads(r, n=65536):
    out = []
    while len(out) < 40:
        try: b = os.read(r, n)
        except BlockingIOError: break
        if not b: break
        out.append((len(b), b[:1].decode()))
    return out
def fill(w, n):
    k = 0
    try:
        while k < 99999: os.write(w, b'f' * n); k += 1
    except BlockingIOError: pass
    return k
def room(w): return bool(select.select([], [w], [], 0)[1])
r, w = new(); print('on', turn(w, 1)); [os.write(w, c * 4096) for c in (b'a', b'b')]; print('two pages', reads(r))
[os.write(w, c * 5) for c in (b'a', b'b', b'c')]; print('three small', reads(r))
os.write(w, b'a' * 10000); os.write(w, b'b'); print('a long one', reads(r))
os.write(w, b'abcdef'); os.write(w, b'xyz'); print('too little asked', os.read(r, 2), reads(r))
r, w = new(); os.write(w, b'a' * 5); os.write(w, b'b' * 5); turn(w, 1); os.write(w, b'c' * 5); os.write(w, b'd' * 5); print('bytes before it', reads(r))
r, w = new(); os.write(w, b'a' * 5); turn(w, 1); os.write(w, b'c' * 5); print('few of those before', os.read(r, 3), reads(r))
r, w = new(); os.write(w, b'a' * 9000); turn(w, 1); os.write(w, b'c' * 5); print('pages before it', reads(r, 5000))
r, w = new(); turn(w, 1); os.write(w, b'a' * 5); print('off', turn(w, 0)); os.write(w, b'b' * 5); os.write(w, b'c' * 5); print('bytes after it', reads(r))
os.write(w, b'd' * 5); os.write(w, b'e' * 5); print('empty, then bytes', reads(r))
r, w = new(); turn(w, 1); os.write(w, b'a' * 5); turn(w, 0); os.write(w, b'b' * 5); turn(w, 1); os.write(w, b'c' * 5); os.write(w, b'd' * 5); print('on, off, on', reads(r))
r, w = new(); turn(w, 1); print('small ones that fit', fill(w, 1), room(w)); os.read(r, 9); print('one gone', room(w), fill(w, 1))
turn(w, 0); print('full, then off', room(w), fill(w, 1)); print('all of it', reads(r))
r, w = new(); print('bytes that fit', fill(w, 1)); turn(w, 1); print('full, then on', room(w), fill(w, 1)); print('all of it', reads(r))
r, w = new(); print('told at the reading end', turn(r, 1)); os.write(w, b'a' * 5); os.write(w, b'b' * 5); print(reads(r))
r, w = new(); v = os.open('/proc/self/fd/%d' % w, os.O_WRONLY | os.O_NONBLOCK); turn(v, 1); os.write(w, b'a'); os.write(w, b'b'); os.write(v, b'c'); os.write(v, b'd'); os.write(w, b'e'); os.write(w, b'f'); print('one of two writers', reads(r))
os.mkfifo('/tmp/bundles'); r = os.open('/tmp/bundles', os.O_RDONLY | os.O_NONBLOCK); w = os.open('/tmp/bundles', os.O_WRONLY | os.O_NONBLOCK); os.write(w, b'a')
for how in os.O_RDONLY, os.O_WRONLY, os.O_RDWR:
    try: os.close(os.open('/tmp/bundles', how | os.O_NONBLOCK | D)); print('opened')
    except OSError as e: print('a pipe with a name, opened for packets', e.errno)
v = os.open('/tmp/bundles', os.O_WRONLY | os.O_NONBLOCK); turn(v, 1); os.write(v, b'b' * 4096); os.write(v, b'c'); os.write(w, b'd'); os.write(w, b'e'); print('told later', reads(r)); os.unlink('/tmp/bundles')
r, w = new(); turn(w, 1); [os.write(w, b'a') for _ in range(9)]; print('made smaller', end=' ')
try: print(fcntl.fcntl(w, 1031, 8 * 4096))
except OSError as e: print(e.errno)
print(fcntl.fcntl(w, 1031, 9 * 4096), len(reads(r)))
r, w = os.pipe2(D | os.O_NONBLOCK); turn(w, 0); os.write(w, b'a'); os.write(w, b'b'); print('made with it, then off', reads(r))
r, w = new(); r2, w2 = new(); turn(w, 1); os.write(w, b'a' * 5); os.write(w, b'b' * 5); print('spliced on', os.splice(r, w2, 100), reads(r2), flush=True)
r, w = new(); r2, w2 = new(); turn(w, 1); os.write(w, b'a' * 5); os.write(w, b'b' * 5); os.write(w2, b'z'); import ctypes; print('teed', ctypes.CDLL(None).tee(r, w2, ctypes.c_size_t(100), 0), reads(r2), reads(r), flush=True)
if not os.fork():
    r, w = os.pipe(); turn(w, 1)
    if not os.fork():
        for i in range(2000): os.write(w, bytes([65 + i % 26]) * (1 + i % 97))
        os._exit(0)
    os.close(w); bad = n = 0
    while b := os.read(r, 65536): bad += b != bytes([65 + n % 26]) * (1 + n % 97); n += 1
    print('two programs', n, 'wrong', bad, flush=True); os._exit(0)
os.wait()
