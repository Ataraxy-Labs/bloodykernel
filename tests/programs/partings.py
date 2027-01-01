# inotify when one file takes another's name, when names come and go, and who may ask to hear at all.
import ctypes, errno, os, shutil, struct, sys
sys.stdout.reconfigure(line_buffering=True)
L = ctypes.CDLL(None, use_errno=True)
TOP = '/tmp/partings'; shutil.rmtree(TOP, ignore_errors=True); os.mkdir(TOP, 0o755); os.chdir(TOP)
BIT = {1: 'read', 2: 'write', 4: 'attrib', 8: 'closed', 16: 'shut', 32: 'open', 64: 'from', 128: 'to', 256: 'made', 512: 'gone', 1024: 'selfgone', 2048: 'selfmoved', 0x8000: 'ignored', 0x40000000: 'folder', 0x2000: 'unmount', 0x4000: 'lost'}
def watch(f, p, mask=0xfff): return L.inotify_add_watch(f, p.encode(), ctypes.c_uint32(mask))
def news(f, who):
    out, seen = [], {}
    while True:
        try: b = os.read(f, 1 << 16)
        except BlockingIOError: return ' '.join(out) or '-'
        while b:
            wd, mask, cookie, n = struct.unpack('iIII', b[:16]); name = b[16:16 + n].rstrip(b'\0').decode(); b = b[16 + n:]
            what = '+'.join(v for k, v in BIT.items() if mask & k)
            out.append(f"{who.get(wd, wd)}:{what}{':' + name if name else ''}{'#' + str(seen.setdefault(cookie, len(seen) + 1)) if cookie else ''}")
def put(p, s='x'):
    with open(p, 'w') as f: f.write(s)
def fresh():
    for x in os.listdir('.'): (shutil.rmtree if os.path.isdir(x) and not os.path.islink(x) else os.unlink)(x)
def scene(title, before, watched, act):
    fresh(); keep = before(); f = L.inotify_init1(0x800); who = {}
    for p in watched: who[watch(f, p)] = p
    try: r = act()
    except OSError as e: r = errno.errorcode[e.errno]
    print(f'{title}: {news(f, who)}' + (f' ({r})' if isinstance(r, str) else ''))
    if isinstance(keep, int): os.close(keep); print('  and once the last who held it lets go:', news(f, who))
    os.close(f)
def two(): put('a'); put('b')
def linked(): two(); os.link('b', 'c')
def held(): two(); return os.open('b', os.O_PATH)
def heldr(): two(); return os.open('b', os.O_RDONLY)
def swap(a, b, flags): return L.syscall(316, -100, a.encode(), -100, b.encode(), flags) and errno.errorcode[ctypes.get_errno()]
over = lambda: os.rename('a', 'b')
for n, b in (('nobody else', two), ('another name', linked), ('an open file', heldr), ('a path only', held)):
    scene(f'a takes the name of b, which {n} has; b is watched', b, ['b'], over)
    scene(f'a takes the name of b, which {n} has; all are watched', b, ['.', 'a', 'b'], over)
scene('a takes the name of its own other link', lambda: (put('a'), os.link('a', 'b'))[1], ['.', 'a'], over)
scene('two files trade names', two, ['.', 'a', 'b'], lambda: swap('a', 'b', 2))
scene('a name that is taken, not to be taken over', two, ['.', 'a', 'b'], lambda: swap('a', 'b', 1))
def dirs(): os.mkdir('d'); os.mkdir('e')
def dirsheld(): dirs(); return os.open('e', os.O_RDONLY)
scene('a folder takes the name of an empty one', dirs, ['.', 'd', 'e'], lambda: os.rename('d', 'e'))
scene('a folder takes the name of an empty one that is open', dirsheld, ['.', 'd', 'e'], lambda: os.rename('d', 'e'))
scene('a file and a folder trade names', lambda: (put('a'), os.mkdir('b'))[1], ['.', 'a', 'b'], lambda: swap('a', 'b', 2))
def apart(): os.mkdir('d'); os.mkdir('e'); put('d/a'); put('e/b'); os.link('e/b', 'c')
scene('into another folder, over a file with another name', apart, ['d', 'e', 'd/a', 'e/b'], lambda: os.rename('d/a', 'e/b'))
scene('into another folder, over it, and the other name is watched', apart, ['.', 'c'], lambda: os.rename('d/a', 'e/b'))
scene('over a symbolic link', lambda: (put('a'), put('t'), os.symlink('t', 'b'))[2], ['.', 't'], over)
scene('a second name is made', lambda: put('a'), ['.', 'a'], lambda: os.link('a', 'b'))
scene('one of two names goes', linked, ['.', 'b'], lambda: os.unlink('c'))
scene('the watched one of two names goes', linked, ['.', 'b'], lambda: os.unlink('b'))
scene('the only name goes', two, ['.', 'b'], lambda: os.unlink('b'))
scene('the only name of an open file goes', heldr, ['.', 'b'], lambda: os.unlink('b'))
scene('an empty folder goes', dirs, ['.', 'e'], lambda: os.rmdir('e'))
scene('an open empty folder goes', dirsheld, ['.', 'e'], lambda: os.rmdir('e'))

# held by what is no open file: a mapping, and a folder that is somebody's place
import mmap
def mapped(how):
    fresh(); two(); fd = os.open('b', os.O_RDWR); m = mmap.mmap(fd, 1); os.close(fd)
    f = L.inotify_init1(0x800); who = {watch(f, 'b'): 'b', watch(f, '.'): '.'}
    how(); print('b is mapped:', news(f, who)); m.close(); print('  and then no more:', news(f, who)); os.close(f)
mapped(over); mapped(lambda: os.unlink('b'))
def placed(how):
    fresh(); dirs(); r, w = os.pipe(); r2, w2 = os.pipe()
    if (pid := os.fork()) == 0: os.chdir('e'); os.write(w, b'x'); os.read(r2, 1); os._exit(0)
    os.read(r, 1); f = L.inotify_init1(0x800); who = {watch(f, 'e'): 'e', watch(f, '.'): '.'}
    how(); print('somebody is in e:', news(f, who)); os.write(w2, b'x'); os.waitpid(pid, 0); print('  and leaves:', news(f, who))
    for x in (f, r, w, r2, w2): os.close(x)
placed(lambda: os.rename('d', 'e')); placed(lambda: os.rmdir('e'))

# one event only, and two who listen
fresh(); two(); f = L.inotify_init1(0x800); g = L.inotify_init1(0x800); wf = {watch(f, 'b', 0x80000fff): 'b'}; wg = {watch(g, 'b'): 'b'}
over(); print('one event only:', news(f, wf), '; the other:', news(g, wg)); os.close(f); os.close(g)
fresh(); two(); f = L.inotify_init1(0x800); g = L.inotify_init1(0x800); wf = {watch(f, 'b', 0x80000400): 'b'}; wg = {watch(g, 'b'): 'b'}
over(); print('one event only, that it is gone:', news(f, wf), '; the other:', news(g, wg)); os.close(f); os.close(g)
# many times over, and nothing is left behind
fresh(); f = L.inotify_init1(0x800); put('b'); bad = 0
for i in range(3000):
    wd = watch(f, 'b'); put('a', str(i)); os.rename('a', 'b')
    if news(f, {wd: 'b'}) != 'b:attrib b:selfgone b:ignored' or open('b').read() != str(i): bad += 1
print('three thousand times: wrong', bad); os.close(f)

# who may ask: whoever may read it
fresh(); f = L.inotify_init1(0x800)
def ask(f, p, mask=0xfff):
    ctypes.set_errno(0); r = watch(f, p, mask); return 'yes' if r > 0 else errno.errorcode.get(ctypes.get_errno(), r)
put('no'); os.mkdir('shut'); put('shut/in'); os.mkdir('see'); put('see/in'); os.mkdir('pass'); put('pass/in')
for p, m in (('shut', 0o700), ('see', 0o744), ('pass', 0o711)): os.chmod(p, m)
for m in (0, 0o400, 0o040, 0o004, 0o002, 0o001, 0o007): put(f'f{m:03o}'); os.chmod(f'f{m:03o}', m); os.mkdir(f'd{m:03o}'); os.chmod(f'd{m:03o}', m)
os.symlink('f000', 'l0'); os.symlink('f004', 'l4')
names = sorted(x for x in os.listdir('.') if x != 'no') + ['shut/in', 'see/in', 'pass/in', 'none', '.']
print('root:', ' '.join(f'{p}={ask(f, p)}' for p in names))
if os.fork() == 0:
    os.setgroups([]); os.setgid(1000); os.setuid(1000)
    print('a user:', ' '.join(f'{p}={ask(f, p)}' for p in names))
    print('a user, the links themselves:', ' '.join(f'{p}={ask(f, p, 0x2000fff)}' for p in ('l0', 'l4')))
    print('a user, folders only:', ' '.join(f'{p}={ask(f, p, 0x1000fff)}' for p in ('f000', 'f004', 'd000', 'd004')), flush=True)
    os._exit(0)
os.wait()
if os.fork() == 0:
    L.prctl(8, 1); os.setgroups([]); os.setresgid(1000, 1000, 1000); os.setresuid(1000, 1000, 1000)
    f2 = L.inotify_init1(0x800); print('a user who watches it already:', ask(f2, 'f004'), ask(f2, 'f004'), flush=True); os._exit(0)
os.wait()
g = open('/dev/null')
for t, a, m in (('no events', f, 0), ('no events, no such listener', 99, 0), ('no such listener', 99, 2), ('not a listener', g.fileno(), 2), ('add and only-new together', f, 0x30000002), ('the same, no such listener', 99, 0x30000002), ('the same, not a listener', g.fileno(), 0x30000002), ('no such file', f, 2)):
    print(f'{t}:', ask(a, 'none' if t == 'no such file' else 'f000', m))
print('only if new, and it is not:', ask(f, 'f000', 0x10000002), '; only if new, and it is:', ask(f, 'no', 0x10000002))
