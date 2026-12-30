# a program gets a root of its own the way bubblewrap does it (Codex, Flatpak), on a machine whose root was moved over the first one, as every initramfs does with switch_root
import ctypes, errno, os
c = ctypes.CDLL(None, use_errno=True); PRIVATE, REC, BIND, MOVE = 1 << 18, 1 << 14, 1 << 12, 1 << 13; NS, USER = 0x20000, 0x10000000
b = lambda s: None if s is None else s.encode()
def r(what, x): print('  ', what, 'ok' if x == 0 else errno.errorcode.get(ctypes.get_errno()), flush=True); return x
def mount(a, t, kind, flags): return c.mount(b(a), b(t), b(kind), ctypes.c_ulong(flags), None)
def write(p, s):
    with open(p, 'w') as f: f.write(s)
def own_root(user, then):
    p = os.fork()
    if p == 0:
        try:
            r('unshare', c.unshare(NS | (USER if user else 0)))
            if user: write('/proc/self/setgroups', 'deny'); write('/proc/self/uid_map', '0 0 1'); write('/proc/self/gid_map', '0 0 1')
            r('private', mount(None, '/', None, PRIVATE | REC)); r('tmpfs', mount('t', '/tmp', 'tmpfs', 0)); os.chdir('/tmp'); os.mkdir('new'); os.mkdir('old')
            r('bind new', mount('new', 'new', None, BIND | REC)); os.mkdir('new/mine'); r('first pivot', c.pivot_root(b'/tmp', b'old')); os.chdir('/'); print('  ', sorted(os.listdir('/')))
            then()
        except OSError as e: print('   raised', e, flush=True)
        os._exit(0)
    os.waitpid(p, 0)
def whole(): # what bubblewrap does next
    r('old one away', c.umount2(b'old', 2)); f = os.open('/', os.O_DIRECTORY); os.chdir('/new'); r('second pivot', c.pivot_root(b'.', b'.')); os.fchdir(f); r('the first away', c.umount2(b'.', 2)); os.chdir('/'); print('  ', sorted(os.listdir('/')), flush=True)
os.makedirs('/var/tmp/r', exist_ok=True)
r('a new tree', mount('n', '/var/tmp/r', 'tmpfs', 0))
for d in 'tmp', 'proc': os.mkdir('/var/tmp/r/' + d)
r('its proc', mount('p', '/var/tmp/r/proc', 'proc', 0)); r('all private', mount(None, '/', None, PRIVATE | REC))
os.chdir('/var/tmp/r'); r('moved over the root', mount('.', '/', None, MOVE)); os.chroot('.'); os.chdir('/')
for user in False, True: print('with users of its own' if user else 'same users', flush=True); own_root(user, whole)
