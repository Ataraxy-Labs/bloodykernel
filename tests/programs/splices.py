# splice, vmsplice, tee and the calls that take a place: what each kind of file says, and how much moves
import ctypes, os, errno, resource, tempfile
L = ctypes.CDLL(None, use_errno=True)
def call(name, *a):
    f = getattr(L, name); f.restype = ctypes.c_long
    ctypes.set_errno(0); r = f(*a)
    return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def lng(x): return ctypes.c_long(x)
def splice(a, b, n, fl=2, oa=None, ob=None):
    return call('splice', a, ctypes.byref(oa) if oa is not None else None, b, ctypes.byref(ob) if ob is not None else None, lng(n), fl)
class iov(ctypes.Structure): _fields_ = [('p', ctypes.c_void_p), ('n', ctypes.c_size_t)]
d = tempfile.mkdtemp(); os.chdir(d)
open('a', 'w').write('0123456789' * 1000)
r, w = os.pipe()
big = ctypes.create_string_buffer(b'x' * 300000, 300000)
# begins with a page: Linux counts the pages a pipe holds and ours the bytes, so from the middle of a page Linux takes a little less at once
one = iov((ctypes.addressof(big) + 4095) & ~4095, 290000)
f = os.open('a', os.O_RDWR); o = os.open('b', os.O_RDWR | os.O_CREAT); ap = os.open('c', os.O_RDWR | os.O_CREAT | os.O_APPEND); wo = os.open('a', os.O_WRONLY); pa = os.open('a', os.O_PATH)
z = os.open('/dev/zero', os.O_RDWR); nu = os.open('/dev/null', os.O_RDWR); full = os.open('/dev/full', os.O_RDWR); ev = os.eventfd(0); di = os.open('.', os.O_RDONLY)
print('file', splice(f, w, 10), os.read(r, 99), os.lseek(f, 0, 1))
off = ctypes.c_longlong(5)
print('place', splice(f, w, 4, 2, off), off.value, os.read(r, 99), os.lseek(f, 0, 1))
for n, x in (('zero', z), ('null', nu), ('full', full), ('event', ev), ('folder', di), ('write only', wo), ('path', pa), ('write end', w), ('same pipe', r)):
    print('from', n, splice(x, w, 7))
print(len(os.read(r, 99)))
os.write(w, b'hello world, hello')
for n, x in (('file', o), ('append', ap), ('null', nu), ('zero', z), ('full', full), ('event', ev), ('folder', di), ('path', pa), ('read end', r)):
    print('to', n, splice(r, x, 2))
print('no pipe', splice(f, o, 2), 'flags', splice(r, o, 2, 64), 'nothing', splice(-1, -1, 0), 'place on a pipe', splice(r, o, 2, 2, off))
print(os.read(r, 99), os.pread(o, 9, 0))
print('empty', splice(r, o, 2))
print('proc', splice(os.open('/proc/sys/kernel/ostype', 0), w, 99), os.read(r, 99))
print('out', call('vmsplice', w, ctypes.byref(one), lng(1), 2))
print('full pipe', call('vmsplice', w, ctypes.byref(one), lng(1), 2), 'bad', call('vmsplice', f, ctypes.byref(one), lng(1), 2))
print('drain', splice(r, o, 65536), os.fstat(o).st_size)
r2, w2 = os.pipe(); os.write(w, b'twice')
print('tee', call('tee', r, w2, lng(99), 2), os.read(r2, 9), os.read(r, 9), call('tee', r, r, lng(9), 2), call('tee', f, w, lng(9), 2))
print('at', call('pwrite', w, b'x', lng(1), lng(0)), call('pread', w, big, lng(1), lng(0)), call('pread', ev, big, lng(8), lng(0)), call('pwrite', wo, b'0', lng(1), lng(0)), call('pread', wo, big, lng(1), lng(0)))
print('ahead', call('readahead', f, lng(0), lng(9)), call('readahead', di, lng(0), lng(9)), call('readahead', wo, lng(0), lng(9)), call('readahead', r, lng(0), lng(9)))
print('range', [call('sync_file_range', x, lng(a), lng(b), c) for x, a, b, c in ((f, 0, 1, 2), (nu, 0, 1, 2), (f, -1, 1, 2), (f, 0, -1, 2), (f, 0, 1, 8), (r, 0, 1, 2), (99, 0, 1, 2))])
print('advice', [L.posix_fadvise(f, lng(0), lng(0), a) for a in range(8)], L.posix_fadvise(r, lng(0), lng(0), 0))
print('send from', [call('sendfile', w, x, None, lng(3)) for x in (f, z, ev, r, di)], len(os.read(r, 99)))
# many descriptors: the lowest free one each time
resource.setrlimit(resource.RLIMIT_NOFILE, (70000, 1048576))
low = os.dup(0); l = [os.dup(0) for i in range(69000)]
print(l == list(range(low + 1, low + 69001)))
os.close(l[500]); os.close(l[40]); print(os.dup(0) == l[40], os.dup(0) == l[500], os.dup(0) == l[-1] + 1)
