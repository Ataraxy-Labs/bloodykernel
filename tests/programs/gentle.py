# opens for reading with flags that change little: O_NOFOLLOW, O_NOCTTY, O_NONBLOCK, O_DIRECTORY, close-on-exec. The first time and again, before and after a link took a file's place, as root and as somebody else
import errno, fcntl, os, stat, sys
B = '/tmp/gentle'; os.makedirs(B + '/d/e'); os.chdir(B)
open('f', 'w').write('plain file'); open('d/g', 'w').write('further down'); open('shut', 'w').write('no'); os.chmod('shut', 0o600)
os.symlink('f', 'lf'); os.symlink('d', 'ld'); os.symlink('gone', 'dead'); os.mkfifo('p')
NF, NT, NB, DI, CE = os.O_NOFOLLOW, os.O_NOCTTY, os.O_NONBLOCK, os.O_DIRECTORY, os.O_CLOEXEC
FL = [0, NF, NT, NB, NF | NT, NF | NB, NF | NT | NB, CE | NF, CE | NF | NT | NB, DI, DI | NF, DI | NT, DI | NF | NT | NB, CE | DI | NF | NT | NB]
def one(p, fl, look):
    try: h = os.open(p, fl)
    except OSError as e: return errno.errorcode[e.errno]
    try:
        # without a look at its flags the file stays what the quick road made it
        x = ('%o %d' % (fcntl.fcntl(h, fcntl.F_GETFL), fcntl.fcntl(h, fcntl.F_GETFD)) + ' ' + [l for l in open('/proc/self/fdinfo/%d' % h) if l[:5] == 'flags'][0].split()[1]) if look else ''
        s = os.fstat(h)
        y = sorted(os.listdir(h)) if stat.S_ISDIR(s.st_mode) else os.read(h, 40).decode()
        return '%s %s' % (x, y)
    finally: os.close(h)
def ask(p, want=None):
    for look in (0, 1):
        for fl in FL:
            if p == 'p' and not fl & NB and not fl & DI: continue
            a = [one(p, fl, look) for _ in range(6)]
            # a plain open in between must not change what the careful one says, nor the other way round
            b = []
            for _ in range(3): b.append(one(p, fl & ~NF if p != 'p' else fl, look)); b.append(one(p, fl, look))
            print('%-8s %7o %s %s%s' % (p, fl, a[0], b[0], '' if len(set(a)) == 1 and len(set(b[::2])) == 1 and set(b[1::2]) == {a[0]} else ' WRONG %r %r' % (a, b)))
for p in ('f', 'lf', 'd', 'ld', 'dead', 'none', 'd/g', 'ld/g', 'd/e', 'ld/e', 'f/x', 'd/none', B + '/f', B + '/lf', B + '/d/g', 'p'): ask(p)
# a file becomes a link and a file again, while it is asked for
bad = 0
for i in range(300):
    if one('f', NF, 0) != ' plain file' or one('f', 0, 0) != ' plain file': bad += 1
    os.rename('f', 'was'); os.symlink('was', 'f')
    if one('f', NF, 0) != 'ELOOP' or one('f', 0, 0) != ' plain file' or one('f', NF | NB, 1) != 'ELOOP': bad += 1
    os.unlink('f'); os.rename('was', 'f')
print('turned into a link and back', bad)
# the same for a folder
for i in range(300):
    if one('d', NF | DI | NT, 0) != " ['e', 'g']": bad += 1
    os.rename('d', 'was'); os.symlink('was', 'd')
    if one('d', NF | DI | NT, 0) != 'ENOTDIR' or one('d', DI | NT, 0) != " ['e', 'g']": bad += 1
    os.unlink('d'); os.rename('was', 'd')
print('the folder too', bad)
# what is set later, and what another program is handed
h = os.open('f', NF | NB); print('%o' % fcntl.fcntl(h, fcntl.F_GETFL)); fcntl.fcntl(h, fcntl.F_SETFL, 0); print('%o' % fcntl.fcntl(h, fcntl.F_GETFL)); k = os.dup(h); print('%o' % fcntl.fcntl(k, fcntl.F_GETFL)); os.close(k); os.close(h)
h = os.open('f', NF | NB); sys.stdout.flush(); q = os.fork()
if q == 0: print('child %o %s' % (fcntl.fcntl(h, fcntl.F_GETFL), os.read(h, 5)), flush=True); os._exit(0)
os.waitpid(q, 0); print('parent', os.read(h, 20)); os.close(h)
# somebody else
sys.stdout.flush(); q = os.fork()
if q == 0:
    os.setgroups([]); os.setgid(1000); os.setuid(1000)
    for p in ('shut', 'f', 'lf', 'd'): print('user', p, [one(p, fl, 0) for fl in (0, NF, NF | NT, NF, DI | NF | NT)])
    sys.stdout.flush(); os._exit(0)
os.waitpid(q, 0); print('done')
