# files that stand for disks: /dev/loop-control, /dev/loopN, their partitions and what /sys/block says of them
import os, errno, struct, fcntl, time
def e(f, *a):
    try: return f(*a)
    except OSError as x: return errno.errorcode[x.errno]
C = os.open('/dev/loop-control', os.O_RDWR)
def new():
    n = fcntl.ioctl(C, 0x4c82); p = f'/dev/loop{n}'
    if not os.path.exists(p): os.mknod(p, 0o60660, os.makedev(7, n)) # a container's own /dev does not grow by itself
    return n, p
def say(n, f): return e(lambda: open(f'/sys/block/loop{n}/{f}').read().strip())
def st64(d): b = bytearray(232); r = e(fcntl.ioctl, d, 0x4c05, b); return r if isinstance(r, str) else (struct.unpack_from('<QQ', b, 24), struct.unpack_from('<I', b, 52)[0], bytes(b[56:120]).split(b'\0')[0])
def free(): # Linux lets go with the last user, and there something else may look at a disk for a moment
    global d; os.close(d)
    for _ in range(100):
        d = os.open(p, os.O_RDWR); r = st64(d)
        if r == 'ENXIO': break
        os.close(d); time.sleep(.03)
    return r
os.chdir('/tmp')
open('a', 'wb').write(b''.join(bytes([i]) * 512 for i in range(20)) + b'tail'); open('b', 'wb').write(b'B' * 10244); open('c', 'wb').write(b'C' * 512)
n, p = new(); d = os.open(p, os.O_RDWR); a = os.open('a', os.O_RDWR); s = os.fstat(d)
print('empty', s.st_mode >> 12, os.major(s.st_rdev) == 7 and os.minor(s.st_rdev) == n, st64(d), e(os.read, d, 5), say(n, 'loop/dio'), e(fcntl.ioctl, d, 0x4c01), e(fcntl.ioctl, d, 0x4c07))
print('bad', e(fcntl.ioctl, d, 0x4c00, 999), e(fcntl.ioctl, d, 0x4c00, C), e(fcntl.ioctl, C, 0x4c80, n), e(fcntl.ioctl, d, 0x4c55), e(fcntl.ioctl, d, 0x5401, bytes(64)))
print('given', e(fcntl.ioctl, d, 0x4c00, a), e(fcntl.ioctl, d, 0x4c00, a), st64(d), say(n, 'size'), say(n, 'dev') == f'7:{n}', os.path.basename(say(n, 'loop/backing_file')), say(n, 'loop/autoclear'), fcntl.ioctl(C, 0x4c82) != n, e(fcntl.ioctl, C, 0x4c81, n))
b = bytearray(8); fcntl.ioctl(d, 0x80081272, b); print('size', struct.unpack('<Q', b), os.lseek(d, 0, 2), e(os.write, d, b'over'), os.pread(d, 9, 10236), os.pread(d, 3, 512 * 7))
print('through', os.pwrite(d, b'hello', 1024), e(os.fsync, d), os.pread(a, 6, 1024))
i = bytearray(232); struct.pack_into('<QQ', i, 24, 512, 1024); struct.pack_into('<I', i, 52, 4 | 1); i[56:60] = b'name'
print('part', e(fcntl.ioctl, d, 0x4c04, bytes(i)) and 1, st64(d), say(n, 'size'), say(n, 'loop/offset'), say(n, 'loop/sizelimit'), say(n, 'loop/autoclear'), os.pread(d, 5, 512), os.pread(d, 4096, 0)[-1:], len(os.pread(d, 4096, 0)))
print('swap', e(fcntl.ioctl, d, 0x4c06, os.open('b', os.O_RDONLY)))
print('gone by itself', free())
r = os.open('a', os.O_RDONLY); print('read only', e(fcntl.ioctl, d, 0x4c00, r), say(n, 'ro'), e(os.write, d, b'x'), st64(d)[1])
print('swap', e(fcntl.ioctl, d, 0x4c06, os.open('b', os.O_RDONLY)), e(fcntl.ioctl, d, 0x4c06, os.open('c', os.O_RDONLY)), os.pread(d, 3, 0), os.path.basename(say(n, 'loop/backing_file')))
def conf(fd, bs, off, lim, fl): c = bytearray(304); struct.pack_into('<II', c, 0, fd, bs); struct.pack_into('<QQ', c, 32, off, lim); struct.pack_into('<I', c, 60, fl); r = e(fcntl.ioctl, d, 0x4c0a, bytes(c)); return r if isinstance(r, str) else 'ok'
x = e(fcntl.ioctl, d, 0x4c01); print('clear', x, free()); print('configure', conf(a, 511, 0, 0, 0), conf(a, 0, 0, 0, 1 << 20), conf(a, 0, 1024, 512, 4), st64(d), os.pread(d, 9, 0), say(n, 'size'))
print('end', free(), say(n, 'loop/dio'))
# a file cut into partitions: losetup -P, partx and what is left when the disk goes while one of them is open
import zlib
def table(*q): return b'\0' * 446 + b''.join(struct.pack('<B3xB3xII', 0, 0x83, a, k) for a, k in q).ljust(64, b'\0') + b'\x55\xaa'
def off(): x = e(fcntl.ioctl, d, 0x4c01); return x, free()
def cuts(): return sorted(x[len(f'loop{n}'):] for x in os.listdir('/dev') if x.startswith(f'loop{n}p')), [(say(n, f'loop{n}p{i}/start'), say(n, f'loop{n}p{i}/size')) for i in (1, 2)], f'loop{n}p1' in open('/proc/partitions').read()
o = os.open('o', os.O_CREAT | os.O_RDWR); os.pwrite(o, table((8, 100), (108, 1000)), 0); os.truncate(o, 1108 * 512 + 100)
print('not looked at', conf(o, 0, 0, 0, 0), cuts(), e(fcntl.ioctl, d, 0x125f)); print('looked at', off(), conf(o, 0, 0, 0, 8), cuts(), say(n, 'loop/partscan'))
q = [os.open(f'/dev/loop{n}p{i}', os.O_RDWR) for i in (1, 2)]
for i, f in enumerate(q): os.pwrite(f, b'%d' % (i + 1) * 5000, 0); print(' ', os.fstat(f).st_rdev != os.fstat(d).st_rdev, os.lseek(f, 0, 2), e(os.pwrite, f, b'x', os.lseek(f, 0, 2)))
os.pwrite(q[0], b'end', 100 * 512 - 3); os.sync(); f = os.pread(o, 1 << 20, 0); print('in the file', f[4095:4098], f[108 * 512 - 4:108 * 512 + 2], f.count(b'1'), f.count(b'2'), zlib.crc32(f))
print('in use', e(fcntl.ioctl, d, 0x125f), e(fcntl.ioctl, d, 0x4c01), st64(d)[1]); os.close(d); os.close(q[0]); print('still there', os.pread(q[1], 3, 0)); os.close(q[1]); time.sleep(.2); d = os.open(p, os.O_RDWR); print('and gone', free(), cuts())
# sectors of 4096, and a file that grew
def ask(c): b = bytearray(8); r = e(fcntl.ioctl, d, c, b); return r if isinstance(r, str) else struct.unpack('<Q', b)[0]
os.truncate(o, 1 << 20); print('big sectors', conf(o, 4096, 0, 0, 0), ask(0x1268), say(n, 'queue/logical_block_size'), ask(0x80081272)); os.truncate(o, 3 << 20); print('grown', ask(0x80081272), e(fcntl.ioctl, d, 0x4c07), ask(0x80081272), say(n, 'size')); print('smaller sectors', e(fcntl.ioctl, d, 0x4c09, 512), ask(0x1268), off())
