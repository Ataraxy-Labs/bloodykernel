# ustat, the oldest way to ask how much is free on a mounted file system: by the number stat tells
import os, ctypes, errno, struct
L = ctypes.CDLL(None, use_errno=True)
def ustat(dev, to=True):
    b = ctypes.create_string_buffer(b'\xaa' * 40, 40)
    if L.syscall(136, ctypes.c_ulong(dev), b if to else None): return errno.errorcode[ctypes.get_errno()]
    return struct.unpack_from('i', b)[0], struct.unpack_from('Q', b, 8)[0], b.raw[16:].hex()
def num(p): d = os.stat(p).st_dev; return os.major(d) << 8 | os.minor(d) & 255 | (os.minor(d) & ~255) << 12
def same(p): v = os.statvfs(p); r = ustat(num(p)); return r if isinstance(r, str) else (r[0] == v.f_bfree, r[1] == v.f_ffree, r[2])
os.makedirs('/tmp/m', exist_ok=True); os.system('mount -t tmpfs -o size=8m,nr_inodes=500 t /tmp/m'); n = num('/tmp/m')
print('empty', ustat(n)); open('/tmp/m/a', 'wb').write(b'x' * 400000); print('a file', ustat(n)); os.unlink('/tmp/m/a'); print('gone', ustat(n)); print('high bits', ustat(n | 1 << 32) == ustat(n), ustat(n, False))
print('others', same('/'), same('/proc'), same('/sys'))
os.system('umount /tmp/m'); print('unmounted', ustat(n)); print('nobody', ustat(0), ustat(0x7f01), ustat(0xffffffff))
