# Who waits for a word stands in line: the first to come is the first to be woken, whoever gave up, was moved from another word or waits for other bits
import ctypes, threading, time
c = ctypes.CDLL(None, use_errno=True); sc = c.syscall
class ts(ctypes.Structure): _fields_ = [('s', ctypes.c_long), ('n', ctypes.c_long)]
W = (ctypes.c_uint * 4096)(); P = 128
def at(k): return ctypes.byref(W, k * 4)
def wake(k, n=1, bits=None): return sc(202, at(k), (1 if bits is None else 10) | P, n, None, None, ctypes.c_uint(bits or 0))
def move(a, b, wake_, n): return sc(202, at(a), 3 | P, wake_, ctypes.c_long(n), at(b), 0)
woke = []
def lie(name, k, limit=None, bits=0xffffffff):
    def f():
        end = ts(*divmod(int((time.monotonic() + limit) * 1e9), 10**9)) if limit else None
        r = sc(202, at(k), 9 | P, 0, ctypes.byref(end) if end else None, None, ctypes.c_uint(bits))
        woke.append(name if r == 0 else name + ' gave up')
    t = threading.Thread(target=f, daemon=True); t.start(); time.sleep(.03); return t
def say(what):
    time.sleep(.08); print(what, ' '.join(woke)); woke.clear()
def one_by_one(k, n):
    for _ in range(n): wake(k); time.sleep(.03)
for x in 'abcde': lie(x, 0)
one_by_one(0, 5); say('in the order they came:')
for x in 'abcdef': lie(x, 0, .25 if x in 'bd' else None)
time.sleep(.4); say('two give up:'); one_by_one(0, 4); say('and the rest in order:')
for x in 'abcdef': lie(x, 0, None, 1 if x in 'ace' else 2)
print('of the second kind', wake(0, 1, 2)); say('woken:'); print('of both', wake(0, 2, 3)); time.sleep(.05); print(sorted(woke)); woke.clear(); one_by_one(0, 3); say('the rest:')
for x in 'xy': lie(x, 1)
for x in 'abcd': lie(x, 0)
for x in 'z': lie(x, 1)
print('moved', move(0, 1, 1, 2)); say('one woken, two moved:')
one_by_one(1, 5); say('those at the other word:'); one_by_one(0, 1); say('who stayed:')
for x in 'abc': lie(x, 0)
print('there and back', move(0, 1, 0, 9), move(1, 0, 0, 9)); one_by_one(1, 1); one_by_one(0, 3); say('woken:')
# a hundred others at the same and at other words come and go meanwhile
for r in range(3):
    n = [0]
    def noise(i):
        for _ in range(20): t = ts(0, 2000000 + i * 10000); sc(202, at(0 if i % 2 else 64 + i), P, 0, ctypes.byref(t), None, 0)
        n[0] += 1
    for x in 'abc': lie(x, 0)
    T = [threading.Thread(target=noise, args=(i,), daemon=True) for i in range(100)]
    for t in T: t.start()
    for t in T: t.join(20)
    print('gone', n[0]); one_by_one(0, 3); say('woken after them:')
print('nobody is left', wake(0, 99), wake(1, 99))
