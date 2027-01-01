# A folder read with every size of buffer, from the middle, twice, into memory that ends, and while it changes
import ctypes, os, struct, mmap
c = ctypes.CDLL(None, use_errno=True); c.mmap.restype = ctypes.c_void_p; E = ctypes.get_errno
os.makedirs('/tmp/ld', exist_ok=True); os.chdir('/tmp/ld')
names = ['a' * (k % 200 + 1) + str(k) for k in range(700)]
for n in names: open(n, 'w').close()
os.mkdir('sub'); os.symlink('x', 'ln'); os.mkfifo('ff'); T = {'sub': 4, 'ln': 10, 'ff': 1, '.': 4, '..': 4}
all_ = sorted(names + list(T))
buf = ctypes.create_string_buffer(300000)
def get(fd, room, to=None): r = c.syscall(217, fd, to if to is not None else buf, room); return r if r >= 0 else -E()
def split(n):
    o = 0; r = []
    while o < n:
        ino, off, l, t = struct.unpack_from('QqHB', buf, o); name = buf.raw[o + 19:o + l].split(b'\0')[0].decode()
        r.append((name, off, l, t, ino)); o += l
    return r, o == n
def good(l): return sorted(x[0] for x in l) == all_ and all(x[3] == T.get(x[0], 8) and x[2] == (19 + len(x[0]) + 8) // 8 * 8 and (x[0] == '..' or x[4] == os.lstat(x[0]).st_ino) for x in l)
for room in 0, 20, 23, 24, 100, 300, 1000, 4096, 32768, 65535, 65536, 65537, 100000, 300000:
    fd = os.open('.', os.O_RDONLY); l = []; calls = []
    while True:
        n = get(fd, room)
        if n <= 0: break
        p, whole = split(n); l += p; calls.append(n <= room and whole)
    again = get(fd, room); os.lseek(fd, 0, 0); first = get(fd, room)
    print('room', room, 'ends', n, 'good', good(l), all(calls), 'again', again, 'from the start', first > 0 or first, 'one call' if len(calls) == 1 else 'more' if calls else 'none'); os.close(fd)
# from each place a name gave
fd = os.open('.', os.O_RDONLY); n = get(fd, 300000); l, _ = split(n); ok = 0
for i in range(0, len(l), 7): os.lseek(fd, l[i][1], 0); m = get(fd, 300000); p, _ = split(m); ok += [x[0] for x in p] == [x[0] for x in l[i + 1:]]
print('from the middle', ok == len(range(0, len(l), 7)))
# into memory that ends
q = c.mmap(None, 1 << 20, 0, 0x22, -1, 0); c.mprotect(ctypes.c_void_p(q), 131072, 3); end = q + 131072
for k in 0, 8, 24, 4096, 70000:
    os.lseek(fd, 0, 0); r = get(fd, 300000, ctypes.c_void_p(end - k)); print('ends after', k, 'an error' if r < 0 else 'some'); os.lseek(fd, 0, 0); print(' and then', good(split(get(fd, 300000))[0]))
os.lseek(fd, l[-1][1], 0); print('nothing left, nowhere to put it', get(fd, 100, ctypes.c_void_p(1)))
# while it changes
os.lseek(fd, 0, 0); get(fd, 300); gone = [x[0] for x in split(get(fd, 300))[0]]
for x in names[:350]:
    if x not in gone: os.unlink(x)
open('new', 'w').close(); os.lseek(fd, 0, 0); p = split(get(fd, 300000))[0]; print('after a change', sorted(x[0] for x in p) == sorted(os.listdir('.') + ['.', '..']), 'new' in [x[0] for x in p])
g = os.open('sub', os.O_RDONLY); print('empty', [x[0] for x in split(get(g, 4096))[0]], get(g, 4096)); os.rmdir('sub'); os.lseek(g, 0, 0); print('removed', get(g, 4096))
p = os.open('/proc/self/fd', os.O_RDONLY); print('proc', [x[0] for x in split(get(p, 4096))[0]][:5], get(p, 4096))
p = os.open('/proc/self/task', os.O_RDONLY); print('proc', get(p, 10), len(split(get(p, 48))[0]), len(split(get(p, 480))[0]), get(p, 480))
