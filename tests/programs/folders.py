# open folders: reading their names, what a stat says of them, closing them at exec, and all that while somebody else makes, moves and removes names there
import ctypes, errno, fcntl, mmap, os, subprocess, sys, tempfile
L = ctypes.CDLL(None, use_errno=True); room = ctypes.create_string_buffer(65536)
def read(h, n=32768):
    k = L.syscall(217, h, room, n)
    if k < 0: return errno.errorcode[ctypes.get_errno()]
    b = room.raw[:k]; l = []; i = 0
    while i < k: m = int.from_bytes(b[i + 16:i + 18], 'little'); l.append(b[i + 19:i + m].split(b'\0')[0].decode() + {4: '/', 10: '@', 8: ''}.get(b[i + 18], '?')); i += m
    return sorted(l)
def go(d): return os.open(d, os.O_RDONLY | os.O_DIRECTORY)
def other(f):
    "done by another program"
    p = os.fork()
    if p == 0: f(); os._exit(0)
    assert os.waitpid(p, 0)[1] == 0
def warm(d):
    for _ in range(4): os.lstat(d); h = go(d); read(h); read(h); os.close(h)
top = tempfile.mkdtemp(); os.chdir(top); os.makedirs('a/b'); open('a/f', 'w').write('x'); os.symlink('f', 'a/l'); warm('a')
h = go('a'); print('names', read(h), read(h), read(h)); print('back to the start', os.lseek(h, 0, 0), read(h))
print('after one more', os.lseek(h, 0, 0), other(lambda: open('a/g', 'w').close()), read(h)); os.close(h); warm('a')
h = go('a'); other(lambda: open('a/i', 'w').close()); print('made before reading', read(h), read(h)); os.close(h); warm('a')
h = go('a'); x = read(h); other(lambda: open('a/late', 'w').close()); print('made after reading', len(x), read(h)); os.close(h); warm('a')
h = go('a'); other(lambda: os.rename('a/g', 'a/k')); print('renamed', read(h)); os.close(h); warm('a')
h = go('a'); mmap.mmap(-1, 1 << 20).close(); print('something else first', read(h), read(h)); os.close(h); h = go('a'); mmap.mmap(-1, 1 << 20).close(); other(lambda: os.rename('a/k', 'a/g')); print('and renamed', read(h), read(h)); os.close(h); warm('a')
h = go('a'); print('too little room', read(h, 20), 'some', len(read(h, 100)) < 8, 'the rest', len(read(h)) < 8, read(h)); os.close(h); warm('a')
h = go('a'); g = os.dup(h); print('two descriptors, one place', len(read(h)), read(g)); os.close(h); os.close(g); warm('a')
h = go('a'); s, t = os.fstat(h), os.stat('a'); print('a stat', s == t, oct(s.st_mode), s.st_nlink); other(lambda: os.chmod('a', 0o711)); print('its rights are new', oct(os.fstat(h).st_mode)); os.chmod('a', 0o755); os.close(h); warm('a')
h = go('a'); other(lambda: os.mkdir('a/more')); print('one more link', os.fstat(h).st_nlink); os.close(h); os.rmdir('a/more'); warm('a')
def tells(f):
    try: r = f(); return r if not isinstance(r, bytes) else len(r)
    except OSError as e: return errno.errorcode[e.errno]
h = go('a'); print('not a file', tells(lambda: os.read(h, 10)), tells(lambda: os.pread(h, 10, 0)), tells(lambda: os.write(h, b'x'))); os.close(h)
for d, how in (('a/f', os.O_DIRECTORY), ('a/l', os.O_DIRECTORY), ('a/l', os.O_NOFOLLOW), ('a', os.O_NOFOLLOW | os.O_DIRECTORY), ('a/none', os.O_DIRECTORY), ('a', os.O_RDWR), ('a/', os.O_DIRECTORY), ('a/.', os.O_DIRECTORY), ('a/b/..', os.O_DIRECTORY)):
    r = []
    for _ in range(3): x = tells(lambda: os.open(d, how)); r.append(x if isinstance(x, str) else (hex(fcntl.fcntl(x, 3)), len(read(x)), os.close(x))[:2])
    print('opened', d, hex(how), r[0] == r[1] == r[2], r[0])
h = go('a'); print('closed at exec', fcntl.fcntl(h, 1), fcntl.fcntl(h, 2, 0), fcntl.fcntl(h, 1), fcntl.fcntl(h, 2, 1), fcntl.fcntl(h, 1), fcntl.fcntl(h, 2, 0), fcntl.fcntl(h, 1))
print('kept over it', subprocess.run([sys.executable, '-c', 'import os; print(len(os.listdir(%d)))' % h], stdout=subprocess.PIPE, close_fds=False).stdout); os.close(h)
h = go('a'); print('gone after it', subprocess.run([sys.executable, '-c', 'import os\ntry: os.fstat(%d); print("there")\nexcept OSError as e: print(e.errno)' % h], stdout=subprocess.PIPE, close_fds=False).stdout); os.close(h)
h = os.open('a/f', os.O_RDONLY); print('a file too', fcntl.fcntl(h, 1), fcntl.fcntl(h, 2, 0), fcntl.fcntl(h, 1), os.read(h, 5)); os.close(h)
os.mkdir('z'); warm('z'); h = go('z'); print('empty', read(h)); g = go('z'); other(lambda: os.rmdir('z')); print('removed', read(g), os.fstat(g).st_nlink); os.lseek(h, 0, 0); print('from the start', read(h)); os.close(h); os.close(g); print('not there', tells(lambda: go('z')))
os.mkdir('z'); os.mkdir('y'); open('y/new', 'w').close(); warm('z'); warm('y'); h = go('z'); other(lambda: os.rename('y', 'z')); print('another put over it', read(h), os.fstat(h).st_nlink); os.close(h); h = go('z'); print('that one', read(h)); os.close(h)
os.makedirs('p/q'); os.mkdir('r'); warm('p/q'); warm('p'); h = go('p/q'); up = lambda: [int.from_bytes(room.raw[i:i + 8], 'little') for i in (0, 24)]; read(h); a = up(); print('dots', a == [os.stat('p/q').st_ino, os.stat('p').st_ino]); os.close(h)
other(lambda: os.rename('p/q', 'r/q')); h = go('r/q'); read(h); print('dots after a move', up() == [a[0], os.stat('r').st_ino]); os.close(h)
os.mkdir('many')
for i in range(700): open('many/%03d' % i, 'w').close()
warm('many'); h = go('many'); n = 0
while (l := read(h, 4096)): n += len(l)
print('many', n); os.close(h)
