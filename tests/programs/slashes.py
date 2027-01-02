# paths with slashes side by side, at the end, and more than eight folders deep: every way of asking gives Linux's answer, the first time and again, also after a name came or went
import ctypes, errno, os, random, hashlib, sys
c = ctypes.CDLL(None, use_errno=True); B = '/tmp/sl'; os.makedirs(B); os.chdir(B); r = random.Random(7)
D = ['a', 'a/b', 'a/b/c', 'a/b/c/d', 'a/b/c/d/e', 'a/b/c/d/e/f', 'a/b/c/d/e/f/g', 'a/b/c/d/e/f/g/h', 'a/b/c/d/e/f/g/h/i', 'a/b/c/d/e/f/g/h/i/j', 'a/b/c/d/e/f/g/h/i/j/k', 'z']
for d in D: os.mkdir(d)
F = [d + '/w' for d in D]
for f in F: open(f, 'w').write(f)
os.symlink('a/b', 'l'); os.symlink('nowhere', 'dead')
buf = ctypes.create_string_buffer(256)
def E(f, *a):
    try: return f(*a)
    except OSError as e: return errno.errorcode[e.errno]
def n(x): return 'ok' if x == 0 else errno.errorcode[ctypes.get_errno()]
def op(p, fl):
    h = E(os.open, p, fl)
    if isinstance(h, int): os.close(h); return 'ok'
    return h
def ask(p):
    s = E(os.stat, p); l = E(os.lstat, p); b = p.encode()
    return [s if isinstance(s, str) else (s.st_mode, s.st_nlink), l if isinstance(l, str) else (l.st_mode, l.st_nlink), E(os.access, p, 0), E(os.access, p, 4), op(p, 0), op(p, os.O_DIRECTORY), n(c.syscall(332, -100, b, 0, 0x7ff, buf)), n(c.syscall(332, -100, b, 0x100, 0x7ff, buf))]
def odd(p):
    o = ''
    for x in p.split('/'): o += x + '/' * r.choice((1, 1, 1, 1, 2, 3))
    return (o.rstrip('/') if r.random() < .7 else o)
def paths(k):
    for i in range(k):
        d = r.choice(D + ['l', 'dead', 'a/w', 'no', 'a/b/no', '.', 'a/..', 'a/./b']); p = d + '/' + r.choice(['w', 'no%d' % r.randrange(40), 'no', 'w/x', 'b', 'no/f', '', '.', '..'])
        p = odd(p); yield p if r.random() < .4 else ('/' * r.choice((1, 1, 2)) + 'tmp' + '/' * r.choice((1, 1, 2)) + 'sl/' + p)
for w in range(12):
    L = list(paths(150)); first = [ask(p) for p in L]; again = [[ask(p) for p in L] for k in range(3)]
    bad = [(p, a, b) for x in again for p, a, b in zip(L, first, x) if a != b]
    print(w, 'same again' if not bad else 'WRONG %r' % bad[:2], hashlib.md5(repr(list(zip(L, first))).encode()).hexdigest()[:10])
    # names come and go: what was missing is there, what was there is missing
    d = r.choice(D); m = d + '/no%d' % r.randrange(40); before = ask(m)[0]; open(m, 'w').close(); there = ask(m); os.unlink(m); print('   ', before, there, ask(m))
    e = r.choice(D[:-1]); os.rename(e, 'moved'); print('   ', ask(e + '/w')[0], ask('moved//w')[0]); os.rename('moved', e); print('   ', ask(e + '/w')[0], ask('moved//w')[0])
# who may not look into a folder gets no answer that was remembered for root
os.chmod('a/b', 0o700); ask('a/b//no'); ask(B + '/a/b/c//no')
sys.stdout.flush(); k = os.fork()
if k == 0: os.setgroups([]); os.setgid(1000); os.setuid(1000); print('user', ask('a/b//no'), ask(B + '/a/b/c//no'), ask('a//no'), flush=True); os._exit(0)
os.waitpid(k, 0); print('done')
