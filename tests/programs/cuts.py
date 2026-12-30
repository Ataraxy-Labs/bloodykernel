# with a second disk: one cut into partitions, by the older kind of table and by GPT. run.py says at the end what the disk's bytes are, looked at from outside
import os, errno, struct, fcntl, zlib, random, subprocess, ctypes
def e(f, *a):
    try: return f(*a)
    except OSError as x: return errno.errorcode[x.errno]
def read(p): return e(lambda: open(p).read())
def size(p): f = os.open(p, os.O_RDONLY); n = os.lseek(f, 0, 2); os.close(f); return n // 512
D = next(x for x in sorted(os.listdir('/sys/block')) if x[:2] == 'vd' and read(f'/sys/block/{x}/size') == '131072\n'); N = 131072
d = os.open('/dev/' + D, os.O_RDWR)
def again(): os.fsync(d); r = e(fcntl.ioctl, d, 0x125f); return r
def pg(op, no, start, n): b = ctypes.create_string_buffer(struct.pack('qqi132x', start * 512, n * 512, no)); r = e(fcntl.ioctl, d, 0x1269, struct.pack('iiiiQ', op, 0, 152, 0, ctypes.addressof(b))); return r if isinstance(r, str) else 0
def names(): return sorted((x for x in os.listdir('/dev') if x.startswith(D) and x != D), key=lambda x: int(x[3:]))
def show(why):
    print(why, 'nodes', [x[3:] for x in names()] == [l.split()[3][3:] for l in open('/proc/partitions') if D in l][1:] == sorted((x[3:] for x in os.listdir('/sys/block/' + D) if x.startswith(D)), key=int))
    for x in names():
        s = os.stat('/dev/' + x); m = os.stat('/dev/' + D).st_rdev; at = '/sys/dev/block/%d:%d/' % (os.major(s.st_rdev), os.minor(s.st_rdev))
        print('  ', x[3:], s.st_rdev - m if os.major(s.st_rdev) == os.major(m) else os.major(s.st_rdev), oct(s.st_mode)[:3], [read(at + f).strip() for f in ('partition', 'start', 'size', 'ro')], os.path.basename(os.path.realpath(at))[3:], os.path.realpath('/sys/class/block/' + x) == os.path.realpath(at), [l for l in read(at + 'uevent').split('\n') if l[:4] in ('PART', 'DEVT')], size('/dev/' + x))

# four of the older kind, one of them with two more inside; the last begins behind the end of the disk
def old(kind, a, n, on=0): return struct.pack('<B3sB3sII', on, b'\0' * 3, kind, b'\0' * 3, a, n)
def table(*p): return b'\0' * 446 + b''.join(p).ljust(64, b'\0') + b'\x55\xaa'
print('empty', again(), names())
os.pwrite(d, table(old(0x83, 2048, 20480, 0x80), old(0x0c, 22528, 30000), old(5, 60000, 60000), old(0x83, N + 8, 100)), 0)
os.pwrite(d, table(old(0x83, 63, 9999), old(5, 20000, 30000)), 60000 * 512); os.pwrite(d, table(old(0x83, 2048, 27952)), 80000 * 512)
print('read', again()); show('older')
def shape(x): f = os.open('/dev/' + x, os.O_RDONLY); b = bytearray(16); r = e(fcntl.ioctl, f, 0x301, b); os.close(f); return r if isinstance(r, str) else struct.unpack('BBHxxxxQ', b)
print('shape', [(x[3:], g if isinstance(g, str) else (0 < g[0] * g[1] * g[2] <= N, g[3])) for x in [D] + names() for g in [shape(x)]]) # heads, sectors and cylinders are the host's

# a file system on one: it is there again after the table was read anew, and nobody may cut the disk while it is used
p = f'/dev/{D}1'; os.makedirs('/tmp/m', exist_ok=True); sh = lambda c: subprocess.run(c, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
print('made', sh(f'mkfs.vfat {p}'), sh(f'mount -t vfat {p} /tmp/m')); open('/tmp/m/f', 'wb').write(b'kept' * 9999)
print('in use', again(), pg(2, 1, 0, 0), e(os.open, p, os.O_RDWR | os.O_EXCL), e(os.open, '/dev/' + D, os.O_RDWR | os.O_EXCL), sh('umount /tmp/m')); print('later', again(), sh(f'mount -t vfat {p} /tmp/m'), open('/tmp/m/f', 'rb').read() == b'kept' * 9999, sh('umount /tmp/m'))

# everybody writes to his own at once: the first and the last bytes, and some that begin and end anywhere
def fill(x, seed):
    r = random.Random(seed); f = os.open('/dev/' + x, os.O_RDWR); n = os.lseek(f, 0, 2); os.lseek(f, 0, 0); left = n
    while left: left -= os.write(f, bytes([seed]) * min(left, 1 << 20))
    for _ in range(60): k = min(n, r.choice([1, 511, 513, 4096, 70000])); at = r.choice([0, n - k, r.randrange(n - k + 1)]); os.pwrite(f, r.randbytes(k), at)
    end = (e(os.pwrite, f, b'x', n), os.pread(f, 1, n)); os.fsync(f); os._exit(0 if end == ('ENOSPC', b'') else 1)
def all_write(but=''):
    k = [x for x in names() if x[3:] != but]; pids = [os.fork() or fill(x, i + 1) for i, x in enumerate(k)]; print('written', [os.waitpid(q, 0)[1] for q in pids])
    ok = True; fcntl.ioctl(d, 0x1261) # what memory had of the whole disk is older
    for x in k:
        at, n = (int(read(f'/sys/class/block/{x}/{f}')) * 512 for f in ('start', 'size')); f = os.open('/dev/' + x, os.O_RDONLY); w = os.open('/dev/' + D, os.O_RDONLY)
        for o in range(0, n, 1 << 20): ok = ok and os.pread(f, min(1 << 20, n - o), o) == os.pread(w, min(1 << 20, n - o), at + o)
        os.close(f); os.close(w)
    print('the whole disk has it too', ok)
all_write('3') # that one is only where the two inside are listed

# GPT, with one that has a number far from the others, and names
def guid(i): return bytes([i]) * 16
def gpt(parts):
    l = bytearray(128 * 128)
    for no, a, b, name in parts: struct.pack_into('<16s16sQQQ72s', l, (no - 1) * 128, guid(0xaf), guid(no), a, b, 0, name.encode('utf-16le'))
    def head(me, other, at): h = struct.pack('<8sIIIIQQQQ16sQIII', b'EFI PART', 0x10000, 92, 0, 0, me, other, 34, N - 34, guid(7), at, 128, 128, zlib.crc32(l)); return h[:16] + struct.pack('<I', zlib.crc32(h)) + h[20:]
    os.pwrite(d, table(old(0xee, 1, N - 1)), 0); os.pwrite(d, head(1, N - 1, 2).ljust(512, b'\0') + l, 512); os.pwrite(d, bytes(l) + head(N - 1, 1, N - 33).ljust(512, b'\0'), (N - 33) * 512)
P = [(1, 40, 1039, 'first'), (2, 1040, 1041, ''), (3, 1043, 50001, 'a b'), (17, 50002, N - 34, 'far')]
gpt(P); print('read', again()); show('GPT'); all_write()
def hurt(why, at): b = os.pread(d, 1, at); os.pwrite(d, bytes([b[0] ^ 1]), at); print(why, again(), [x[3:] for x in names()]); os.pwrite(d, b, at)
hurt('first head', 512 + 60); hurt('second head', (N - 1) * 512 + 60); hurt('an entry', 1024 + 40); hurt('kind of the older table', 450); print('whole again', again(), [x[3:] for x in names()])

# one at a time
print('one goes', pg(2, 2, 0, 0), pg(2, 2, 0, 0), pg(1, 9, 1000, 60), pg(1, 1, 1040, 2), pg(1, 9, 1040, 2), pg(3, 3, 1043, 40000), pg(3, 3, 1044, 40000), pg(1, 4, N, 8), pg(1, 0, 41050, 8)); show('now')
f = os.open(f'/dev/{D}3', os.O_RDWR); g = os.open(f'/proc/self/fd/{f}', os.O_RDWR); print('by its number', os.fstat(g).st_ino == os.stat(f'/dev/{D}3').st_ino, os.fstat(g).st_rdev == os.fstat(f).st_rdev, os.pread(g, 9, 0) == os.pread(f, 9, 0), pg(2, 3, 0, 0), again()); os.close(f); os.close(g); print('closed', again(), [x[3:] for x in names()])
os.sync()
