# names and facts of files on a disk are forgotten (drop_caches) while programs use them: each stays the same file, with its number, facts, names and bytes
import ctypes, hashlib, os, random, stat, struct, time
L = ctypes.CDLL(None, use_errno=True); T = '/usr/lib'
def drop(v): open('/proc/sys/vm/drop_caches', 'w').write(v)
def facts(p):
    s = os.lstat(p); r = [s.st_ino, s.st_mode, s.st_nlink, s.st_uid, s.st_gid, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_blocks]
    if stat.S_ISLNK(s.st_mode): r.append(os.readlink(p))
    elif stat.S_ISDIR(s.st_mode): r.append(sorted(os.listdir(p)))
    else: r.append(hashlib.md5(open(p, 'rb').read()).digest())
    return r
def tree(): return {p: facts(p) for d, a, b in os.walk(T) for p in [d] + [d + '/' + x for x in a + b]}
a = tree(); files = [p for p in a if stat.S_ISREG(a[p][1])]; print('enough files', len(files) > 500)
for v in '3', '2', '1': drop(v); b = tree(); print('forgotten with', v, 'and different', sum(a[p] != b.get(p) for p in a), len(a) == len(b), flush=True)
big = max((p for p in a if stat.S_ISDIR(a[p][1])), key=lambda p: len(a[p][-1])); d = os.open(big, 0); buf = ctypes.create_string_buffer(1024); got = []
def some():
    n = L.syscall(217, d, buf, 1024); q = 0
    while q < n: l = struct.unpack_from('H', buf, q + 16)[0]; got.append(buf.raw[q + 19:q + l].split(b'\0')[0].decode()); q += l
    return n
some(); f = os.open(files[0], 0); o = os.open(files[1], os.O_PATH); os.chdir(big)
for _ in range(3): drop('2'); b = tree()
while some() > 0: pass
print('a folder half read', sorted(got) == sorted(a[big][-1] + ['.', '..']))
print('open files', os.fstat(f).st_ino == a[files[0]][0], hashlib.md5(os.read(f, 1 << 27)).digest() == a[files[0]][-1], os.fstat(o).st_ino == a[files[1]][0])
print('where it stands', os.getcwd() == big, sorted(os.listdir('.')) == a[big][-1])
r, w = os.pipe(); end = time.time() + 8
for k in range(3):
    if os.fork() == 0:
        random.seed(k); n = bad = 0
        while time.time() < end:
            if n % 200 == 0: near = random.sample(files, 6)
            p = near[n % 6]; n += 1; h = os.open(p, 0); s = os.fstat(h); os.close(h); bad += (s.st_ino, s.st_size) != (a[p][0], a[p][5]) or os.stat(p).st_ino != a[p][0]
        os.write(w, b'%d %d\n' % (n > 200, bad)); os._exit(0)
while time.time() < end: drop('2')
for _ in range(3): os.wait()
print('three read while one forgets', os.read(r, 999).decode().split())
