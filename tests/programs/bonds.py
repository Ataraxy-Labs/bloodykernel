# what is known of a path holds while other names come and go in the folders on its way, and not a moment longer than it is true: every change to one name, one right or one folder is seen by the next call, in whatever way the path is asked for
import ctypes, errno, os, random, shutil, sys, threading
c = ctypes.CDLL(None, use_errno=True); buf = ctypes.create_string_buffer(256)
B = '/tmp/bonds'; os.makedirs(B); os.chdir(B); r = random.Random(11)
def E(f, *a):
    try: return f(*a)
    except OSError as e: return errno.errorcode[e.errno]
def rd(p, fl=0):
    h = E(os.open, p, fl)
    if isinstance(h, str): return h
    try: return E(os.read, h, 60)
    finally: os.close(h)
def ls(p):
    h = E(os.open, p, os.O_DIRECTORY | os.O_NOCTTY | os.O_NONBLOCK | os.O_NOFOLLOW)
    if isinstance(h, str): return h
    try: return sorted(os.listdir(h))
    finally: os.close(h)
def st(f, p):
    s = E(f, p)
    return s if isinstance(s, str) else (oct(s.st_mode), s.st_nlink, s.st_size if s.st_mode & 0o100000 else '-', s.st_uid)
def sx(p): return 'ok' if c.syscall(332, -100, p.encode(), 0, 0x7ff, buf) == 0 else errno.errorcode[ctypes.get_errno()]
def ask(p): return [st(os.stat, p), st(os.lstat, p), E(os.access, p, 0), E(os.access, p, 4), rd(p), rd(p, os.O_NOFOLLOW), ls(p), sx(p)]
def warm(ps):
    for _ in range(4):
        for p in ps: ask(p)
def put(p, t):
    with open(p, 'w') as f: f.write(t)
def step(what, do, ps):
    warm(ps); do(); print(what)
    for p in ps:
        a = ask(p); b = [ask(p) for _ in range(3)]
        print('   ', p, a, '' if all(x == a for x in b) else 'WRONG %r' % b)
def both(*ps): return [x for p in ps for x in (p, B + '/' + p)]
os.makedirs('a/b/c'); os.makedirs('z'); put('a/b/c/f', 'one'); put('a/b/g', 'two'); put('a/h', 'three'); put('z/f', 'other'); os.makedirs('z/c'); put('z/c/f', 'zc'); put('z/g', 'zg')
os.symlink('a/b', 'l'); os.symlink('../h', 'a/b/up')
P = both('a/b/c/f', 'a/b/c', 'a/b/c/none', 'a/b/g', 'l/c/f', 'a/b/up', 'a/b/../h', 'a/b/c/../g')
step('another name in the folder', lambda: put('a/b/x', 'x'), P)
step('another name goes', lambda: os.unlink('a/b/x'), P)
step('the missing name comes', lambda: put('a/b/c/none', 'here'), P)
step('and goes', lambda: os.unlink('a/b/c/none'), P)
step('a file is replaced', lambda: (put('a/b/c/new', 'second'), os.rename('a/b/c/new', 'a/b/c/f')), P)
step('two folders change places', lambda: c.syscall(316, -100, b'a/b', -100, b'z', 2), P + both('z/c/f', 'z/g'))
step('and back', lambda: c.syscall(316, -100, b'a/b', -100, b'z', 2), P + both('z/c/f', 'z/g'))
step('a folder on the way is renamed', lambda: os.rename('a/b', 'a/q'), P + both('a/q/c/f', 'a/q/up'))
step('another takes its name', lambda: os.rename('z', 'a/b'), P + both('a/q/c/f'))
step('all as it was', lambda: (os.rename('a/b', 'z'), os.rename('a/q', 'a/b')), P)
step('a folder moves, .. leads elsewhere', lambda: os.rename('a/b', 'z/b'), P + both('z/b/../g', 'z/b/up', 'z/b/c/../g'))
step('back', lambda: os.rename('z/b', 'a/b'), P)
step('a link leads elsewhere', lambda: (os.unlink('l'), os.symlink('z', 'l')), P)
step('a folder becomes a link', lambda: (os.rename('a/b', 'a/r'), os.symlink('r', 'a/b')), P)
step('and a folder again', lambda: (os.unlink('a/b'), os.rename('a/r', 'a/b')), P)
step('a folder becomes a file', lambda: (os.rename('a/b/c', 'a/keep'), put('a/b/c', 'plain')), P)
step('a folder again', lambda: (os.unlink('a/b/c'), os.rename('a/keep', 'a/b/c')), P)
step('gone with all in it', lambda: shutil.rmtree('a/b/c'), P)
step('made anew', lambda: (os.mkdir('a/b/c'), put('a/b/c/f', 'again')), P)
step('a second name', lambda: os.link('a/b/c/f', 'a/b/c/none'), P)
step('only the first goes', lambda: os.unlink('a/b/c/f'), P)
step('renamed to it', lambda: os.rename('a/b/c/none', 'a/b/c/f'), P)
step('times of a folder', lambda: (os.utime('a/b', (5, 5)), os.utime('a/b/c', (7, 7))), P); print(int(os.stat('a/b').st_mtime), int(os.stat('a/b/c').st_mtime))
# what a stat says of a folder follows every name in it
for k in range(4):
    warm(both('a/b', 'a')); os.mkdir('a/b/m%d' % k); print(st(os.stat, 'a/b'), st(os.stat, B + '/a/b'), ls('a/b')); m = os.stat('a/b').st_mtime_ns; put('a/b/t%d' % k, ''); print(os.stat('a/b').st_mtime_ns >= m, ls(B + '/a/b'))
# rights, as somebody else
sys.stdout.flush(); go, went = os.pipe(); said, say = os.pipe(); k = os.fork()
if k == 0:
    os.setgroups([]); os.setgid(1000); os.setuid(1000)
    while True:
        what = os.read(go, 1)
        if what == b'e': os._exit(0)
        warm(P) if what == b'w' else print('    user', [ask(p) for p in P], flush=True); os.write(say, b'.')
def user(what): os.write(went, what); os.read(said, 1)
for what, do in [('open to all', lambda: None), ('a/b shut', lambda: os.chmod('a/b', 0o700)), ('only to pass', lambda: os.chmod('a/b', 0o711)), ('a shut', lambda: os.chmod('a', 0o700)), ('open', lambda: (os.chmod('a', 0o755), os.chmod('a/b', 0o755))), ('a/b is the user\'s and shut to others', lambda: (os.chown('a/b', 1000, 1000), os.chmod('a/b', 0o700))), ('not his any more', lambda: os.chown('a/b', 0, 0)), ('the file shut', lambda: (os.chmod('a/b', 0o755), os.chmod('a/b/c/f', 0o600)))]:
    user(b'w'); warm(P); do(); print(what, flush=True); user(b'a')
os.write(went, b'e'); os.waitpid(k, 0)
# the folder we stand in goes, comes under another name, loses its name for good
os.chmod('a/b/c/f', 0o644); os.chdir('a/b'); Q = ['c/f', './c/f', '../h', '..', '.', 'g', 'no']
step('standing in it: renamed', lambda: os.rename(B + '/a/b', B + '/a/w'), Q)
step('standing in it: moved', lambda: os.rename(B + '/a/w', B + '/z/w'), Q + ['../g'])
os.makedirs(B + '/a/gone'); os.chdir(B + '/a/gone'); step('standing in it: removed', lambda: os.rmdir(B + '/a/gone'), ['.', '..', 'no', '../h']); os.chdir(B)
# at random: after every change all ways of asking agree with a path nobody has asked for before
def fresh(p): return '/' * r.randrange(2, 9) + 'tmp' + '/' * r.randrange(1, 9) + 'bonds' + '/' * r.randrange(1, 9) + p
os.makedirs('t/0/0'); D = ['t/%d/%d' % (i, j) for i in range(3) for j in range(3)]; bad = 0
for n in range(1500):
    x = r.choice(D); y = r.choice(D); k = r.randrange(9); f = '/f%d' % r.randrange(3)
    if k == 0: E(os.makedirs, x)
    elif k == 1: E(put, x + f, str(n))
    elif k == 2: E(os.unlink, x + f)
    elif k == 3: E(os.rename, x, y)
    elif k == 4: E(os.rename, x + f, y + '/f0')
    elif k == 5: E(os.rename, 't/%d' % r.randrange(3), 't/%d' % r.randrange(3))
    elif k == 6: E(os.symlink, r.choice(['../0', '../1/2', 'f1', '0']), x + f)
    elif k == 7: shutil.rmtree(x, True)
    else: E(os.chmod, x, r.choice([0o755, 0o700]))
    for p in [r.choice(D) + r.choice(['', '/f0', '/f1', '/f2', '/..', '/../0/f0']) for _ in range(6)]:
        v = [ask(p), ask(B + '/' + p), ask(fresh(p)), ask(p)]
        if not v[0] == v[1] == v[2] == v[3]:
            bad += 1
            if bad < 4: print('WRONG', n, p, v)
print('at random', bad)
# one makes, renames and removes names beside the path; the path holds all the time
os.makedirs('s/u'); put('s/u/f', 'still'); stop = []; miss = []
def churn(i):
    n = 0
    while not stop: n += 1; p = 's/%d.%d' % (i, n % 7); put(p, ''); os.rename(p, p + 'x'); os.unlink(p + 'x')
def look():
    while not stop:
        for p in ('s/u/f', B + '/s/u/f'):
            if rd(p) != b'still' or st(os.stat, p)[2] != 5 or rd(p + 'no') != 'ENOENT': miss.append(p)
T = [threading.Thread(target=churn, args=(i,)) for i in range(2)] + [threading.Thread(target=look) for _ in range(2)]
[t.start() for t in T]; import time; time.sleep(6); stop.append(1); [t.join() for t in T]; print('beside it', len(miss))
# a name that is always there, whichever file it is; one that is there or not
put('s/v', 'old'); stop.clear(); miss.clear(); kids = []
sys.stdout.flush()
for i in range(3):
    k = os.fork()
    if k == 0:
        n = 0
        for _ in range(4000):
            if rd('s/v') not in (b'old', b'new') or rd(B + '/s/v', os.O_NOFOLLOW) not in (b'old', b'new'): n += 1
        os._exit(min(n, 200))
    kids.append(k)
for n in range(1500): put('s/w%d' % (n % 3), ('old', 'new')[n % 2]); os.rename('s/w%d' % (n % 3), 's/v'); miss.append(rd('s/v') != (b'old', b'new')[n % 2])
print('always there', [os.waitpid(k, 0)[1] >> 8 for k in kids], sum(miss)); print('done')
