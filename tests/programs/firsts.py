# A large first write that goes with the connect, from memory nobody has touched yet: the kernel has to stop for it, and the connect is over by then
import errno, mmap, os, socket as S, threading
os.path.exists('/bin/busybox') and os.system('/bin/busybox ifconfig lo 127.0.0.1 up')
FAST = 0x20000000; N = 3000000
def say(f, *a):
    try: return f(*a)
    except OSError as e: return errno.errorcode[e.errno]
def once(fam, what, how):
    here = '127.0.0.1' if fam == 2 else '::1'
    l = S.socket(fam); l.bind((here, 0)); l.listen(5); s = S.socket(fam); got = []
    def eat():
        a = l.accept()[0]; d = bytearray()
        while x := a.recv(65536): d += x
        got.append(d)
    x = threading.Thread(target=eat); x.start(); to = l.getsockname()
    r = how(s, what, to); again = say(s.sendto, b'end', FAST, to); s.close()
    if not isinstance(r, int): say(S.create_connection, to[:2])
    x.join(); l.close()
    return r, 'again', again, 'came', len(got[0]), 'right', got[0][:len(what)] == bytes(what)
def fresh(): return mmap.mmap(-1, N, mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
def filed():
    f = os.memfd_create('x'); os.write(f, bytes(i * 7 % 251 for i in range(4096)) * 733); return mmap.mmap(f, N, mmap.MAP_PRIVATE)
whole = lambda s, m, to: say(s.sendto, m, FAST, to)
parts = lambda s, m, to: say(s.sendmsg, [memoryview(m)[:1000000], memoryview(m)[1000000:]], [], FAST, to)
for fam in 2, 10:
    for name, make in ('touched', lambda: b'z' * N), ('untouched', fresh), ('a file', filed):
        for way, how in ('sendto', whole), ('sendmsg', parts):
            print('v4' if fam == 2 else 'v6', name, way, *once(fam, make(), how), flush=True)
# sendmmsg: only the first message may connect, the second one finds it done
import ctypes as C
L = C.CDLL(None, use_errno=True)
class Iov(C.Structure): _fields_ = [('at', C.c_void_p), ('n', C.c_size_t)]
class Hdr(C.Structure): _fields_ = [('name', C.c_void_p), ('len', C.c_uint32), ('iov', C.c_void_p), ('iovs', C.c_size_t), ('ctl', C.c_void_p), ('ctls', C.c_size_t), ('flags', C.c_int), ('pad', C.c_uint32), ('sent', C.c_uint32)]
for name, make in ('touched', lambda: bytearray(b'z' * 300000)), ('untouched', lambda: mmap.mmap(-1, 300000)):
    l = S.socket(); l.bind(('127.0.0.1', 0)); l.listen(5); s = S.socket(); m = make()
    to = C.create_string_buffer(b'\x02\x00' + l.getsockname()[1].to_bytes(2, 'big') + bytes([127, 0, 0, 1]) + bytes(8), 16)
    v = Iov(C.addressof(C.c_char.from_buffer(m)), 300000); h = (Hdr * 2)(*[Hdr(C.addressof(to), 16, C.addressof(v), 1, None, 0, 0, 0, 0) for _ in range(2)])
    r = L.sendmmsg(s.fileno(), h, 2, FAST); e = errno.errorcode.get(C.get_errno()) if r < 0 else None; s.close()
    n = 0
    if r > 0:
        a = l.accept()[0]
        while x := a.recv(65536): n += len(x)
    print('sendmmsg', name, r, e, h[0].sent, h[1].sent, 'came', n, flush=True)
