# inotify with thousands of folders watched: each change is told to whoever asked for it and to nobody else, whichever watches have gone meanwhile; and one change costs the same as with few.
import ctypes, os, random, shutil, struct, time
L = ctypes.CDLL(None, use_errno=True)
TOP = '/tmp/hears'; shutil.rmtree(TOP, ignore_errors=True); os.mkdir(TOP)
MAKE, GONE, IGNORED = 0x100, 0x200, 0x8000
def watch(f, p, mask=MAKE | GONE): return L.inotify_add_watch(f, p.encode(), mask)
def news(f):
    out = []
    while True:
        try: b = os.read(f, 1 << 16)
        except BlockingIOError: return out
        while b:
            wd, mask, _, n = struct.unpack('iIII', b[:16]); out.append((wd, mask, b[16:16 + n].rstrip(b'\0').decode())); b = b[16 + n:]
def touch(d, name): open(f'{d}/{name}', 'w').close(); os.unlink(f'{d}/{name}')
def cost(d):
    best = 9
    for _ in range(9):
        t = time.perf_counter()
        for _ in range(40): touch(d, 'x')
        best = min(best, time.perf_counter() - t)
    return best

random.seed(3)
ears = [L.inotify_init1(0x800) for _ in range(3)]
dirs = [f'{TOP}/{i}' for i in range(150)]
for d in dirs: os.mkdir(d)
have = [{} for _ in ears]                                   # for each listener: folder -> number of its watch
bad = said = 0
for step in range(1500):
    k = random.randrange(3); d = random.choice(dirs); what = random.random()
    if what < 0.45:                                         # watched, or once more, which gives the same number
        wd = watch(ears[k], d)
        if wd < 0 or have[k].get(d, wd) != wd: bad += 1
        have[k][d] = wd
    elif what < 0.7:
        if d in have[k]:
            wd = have[k].pop(d); r = L.inotify_rm_watch(ears[k], wd)
            if r != 0 or news(ears[k]) != [(wd, IGNORED, '')]: bad += 1
    elif what < 0.74:                                       # the folder itself goes, and another gets its name
        os.rmdir(d)
        for j in range(3):
            if news(ears[j]) != ([(have[j].pop(d), IGNORED, '')] if d in have[j] else []): bad += 1
        os.mkdir(d)
    elif what < 0.75:                                       # a listener goes with all its watches
        os.close(ears[k]); ears[k] = L.inotify_init1(0x800); have[k] = {}
    else:
        touch(d, f'n{step}')
        for j in range(3):
            want = [(have[j][d], m, f'n{step}') for m in (MAKE, GONE)] if d in have[j] else []
            said += len(want)
            if news(ears[j]) != want: bad += 1
print('wrong', bad, 'told', said > 300)

for f in ears: os.close(f)
f = L.inotify_init1(0x800); watch(f, dirs[0]); few = cost(dirs[0]); quiet = f'{TOP}/quiet'; os.mkdir(quiet); news(f)
for i in range(4000): os.mkdir(f'{TOP}/m{i}'); watch(f, f'{TOP}/m{i}')
many = cost(dirs[0]); news(f)
print('with four thousand folders watched a change costs less than twice as much', many < 2 * few)
