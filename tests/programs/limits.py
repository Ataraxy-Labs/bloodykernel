# what a group of programs may use: memory and processor time. Prints the same on Linux and on Bloody Kernel.
import os, time, mmap, signal, errno, sys, ctypes, tempfile
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
rd = lambda p: open(p).read()
def wr(p, s):
    fd = os.open(p, 1)
    try: return os.write(fd, s.encode()) and 0
    except OSError as e: return errno.errorcode[e.errno]
    finally: os.close(fd)
B = tempfile.mkdtemp(); m = c.mount(b'cg', B.encode(), b'cgroup2', 0, None); K = B + '/lim'
os.makedirs(B + '/me', exist_ok=True)
for p in rd(B + '/cgroup.procs').split(): wr(B + '/me/cgroup.procs', p)
wr(B + '/cgroup.subtree_control', '+memory +cpu +pids'); M = 1 << 20
N = [0]
def new(**k):
    N[0] += 1; d = f'{K}{N[0]}'; os.mkdir(d)
    for a, b in k.items(): wr(d + '/' + a.replace('_', '.', 1), b)
    if os.path.exists(d + '/memory.swap.max'): wr(d + '/memory.swap.max', '0')
    return d
def ev(d, f='memory.events'): return {a: int(b) for a, b in (l.split() for l in rd(d + '/' + f).splitlines())}
def run(d, f, wait=True):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.close(r); wr(d + '/cgroup.procs', '0')
        try: o = repr(f())
        except BaseException as e: o = 'raised ' + repr(e)
        os.write(w, o.encode()); os._exit(0)
    os.close(w)
    if not wait: return p, r
    return done((p, r))
def done(x):
    b = b''
    while (y := os.read(x[1], 65536)): b += y
    os.close(x[1]); s = os.waitpid(x[0], 0)[1]; return b.decode() if s == 0 else ('killed', s)
def eat(n, hold=0, m=None):
    q = mmap.mmap(-1, n * M, mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
    for i in range(0, n * M, 4096): q[i] = 1
    time.sleep(hold); return q
def fits():
    d = new(memory_max='80M'); a = int(rd(d + '/memory.current'))
    def f(): q = eat(40); return 40 * M <= int(rd(d + '/memory.current')) < 60 * M
    o = [a, run(d, f)]; e = ev(d); return o, e['oom'], e['oom_kill'], int(rd(d + '/memory.current')) < 8 * M, 40 * M <= int(rd(d + '/memory.peak')) <= 80 * M, os.rmdir(d)
T('fits', fits)
def over():
    d = new(memory_max='40M'); r = run(d, lambda: eat(80) and 1); e = ev(d); l = ev(d, 'memory.events.local')
    return r, e['oom'], e['oom_kill'], e['oom_group_kill'], e['max'] > 0, l['oom_kill'], 32 * M < int(rd(d + '/memory.peak')) <= 40 * M, int(rd(d + '/memory.current')) < 8 * M, os.rmdir(d)
T('over', over)
def biggest():
    d = new(memory_max='60M'); a = run(d, lambda: eat(35, 5) and 'big done', False); time.sleep(.5); b = run(d, lambda: eat(30) and 'small done'); t = time.time(); r = done(a); e = ev(d); return r, time.time() - t < 3, e['oom_kill'] == 1 + (b[0] == 'killed'), os.rmdir(d) # Linux at times takes the small one too, when the big one's memory isn't back yet
T('biggest goes', biggest)
def spared():
    d = new(memory_max='60M')
    def f(): wr('/proc/self/oom_score_adj', '-1000'); return eat(35, 1.5) and 'kept'
    a = run(d, f, False); time.sleep(.5); b = run(d, lambda: eat(40) and 'small done'); return b, done(a), ev(d)['oom_kill'], os.rmdir(d)
T('spared', spared)
def together():
    d = new(memory_max='60M'); r0 = wr(d + '/memory.oom.group', '1'), rd(d + '/memory.oom.group'), wr(d + '/memory.oom.group', '2'); a = run(d, lambda: time.sleep(5), False); time.sleep(.2); b = run(d, lambda: eat(90) and 1); r = done(a); e = ev(d); return r0, b, r, e['oom_kill'], e['oom_group_kill'], os.rmdir(d)
T('together', together)
def nested():
    d = new(memory_max='40M'); wr(d + '/cgroup.subtree_control', '+memory'); s = d + '/in'; os.mkdir(s); r = run(s, lambda: eat(80) and 1); a, b, l = ev(s), ev(d), ev(d, 'memory.events.local')
    return r, a['oom'], a['oom_kill'], b['oom'], b['oom_kill'], l['oom'], l['oom_kill'], rd(s + '/memory.max'), os.rmdir(s), os.rmdir(d)
T('nested', nested)
def lowered():
    d = new(); a = run(d, lambda: eat(50, 5) and 'x', False); time.sleep(.6); t = time.time(); r = wr(d + '/memory.max', '20M'); x = done(a); return r, x, time.time() - t < 3, ev(d)['oom_kill'], os.rmdir(d)
T('lowered', lowered)
def files():
    os.makedirs('/tmp/x', exist_ok=True); c.mount(b't', b'/tmp/x', b'tmpfs', 0, None); d = new(memory_max='60M')
    def f(): open('/tmp/x/f', 'wb').write(b'x' * 20 * M); return int(rd(d + '/memory.current')) >= 20 * M
    o = [run(d, f), 20 * M <= int(rd(d + '/memory.current')) < 32 * M, 20 * M <= int([l for l in rd(d + '/memory.stat').splitlines() if l.startswith('file ')][0].split()[1]) < 24 * M]; o += [run(d, lambda: eat(55) and 1)]; os.unlink('/tmp/x/f'); time.sleep(.2); o += [int(rd(d + '/memory.current')) < 8 * M, run(d, lambda: eat(30) and 'fits again')]
    def g():
        b = b'x' * M
        with open('/tmp/x/g', 'wb') as h:
            for i in range(100): h.write(b)
        return 'wrote'
    o += [run(d, g)]; os.unlink('/tmp/x/g'); c.umount2(b'/tmp/x', 0); return o, os.rmdir(d)
T('files in memory', files)
def shared():
    d = new(memory_max='60M')
    def f():
        q = eat(30); ps = []
        for i in range(4):
            p = os.fork()
            if p == 0: x = sum(q[j] for j in range(0, 30 * M, 4096)); os._exit(x == 7680)
            ps.append(p)
        return [os.waitpid(p, 0)[1] for p in ps], int(rd(d + '/memory.current')) < 60 * M
    o = [run(d, f)]
    def g():
        q = eat(35); p = os.fork()
        if p == 0:
            for j in range(0, 35 * M, 4096): q[j] = 2
            os._exit(0)
        os.waitpid(p, 0); return 'parent lives'
    r = run(d, g); wr(d + '/cgroup.kill', '1'); time.sleep(.3); return o, ev(d)['oom_kill'] >= 1, os.rmdir(d)
T('after fork', shared)
def spin(s):
    t = time.time(); n = time.process_time()
    while time.time() - t < s: pass
    return (time.process_time() - n) / s
def cpu():
    d = new(cpu_max='20000 100000'); x = float(run(d, lambda: spin(2))); s = ev(d, 'cpu.stat'); free = new(); y = float(run(free, lambda: spin(.5))); z = ev(free, 'cpu.stat')
    return .14 < x < .27 or x, y > .6 or y, 15 <= s['nr_periods'] <= 25 or s, 13 <= s['nr_throttled'] <= 22 or s, s['throttled_usec'] > 1000000 or s, 300000 < s['usage_usec'] < 560000 or s, z['nr_throttled'], sorted(s), os.rmdir(d), os.rmdir(free)
T('processor', cpu)
def cpu_shared():
    d = new(cpu_max='30000 100000'); a = [run(d, lambda: spin(2), False) for _ in range(3)]; t = sum(float(done(x)) for x in a); wr(d + '/cpu.max', 'max'); y = float(run(d, lambda: spin(.4))); return .2 < t < .42 or t, y > .6 or y, rd(d + '/cpu.max'), [wr(d + '/cpu.max', q) for q in ('500 100000', '20000 500', '20000 2000000', 'x', '20000 50000', '')], rd(d + '/cpu.max'), os.rmdir(d)
T('processor for three', cpu_shared)
