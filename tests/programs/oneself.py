# Signals a program sends itself: who they say they are from, which of them arrive, and the wide registers on the way through a handler
import ctypes, os, signal, struct, mmap
c = ctypes.CDLL(None, use_errno=True); S = signal
H = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p); got = []
class A(ctypes.Structure): _fields_ = [('h', H), ('m', ctypes.c_ubyte * 128), ('f', ctypes.c_int), ('r', ctypes.c_void_p)]
def told(s, i, u): b = ctypes.string_at(i, 32); got.append((s, struct.unpack_from('iii', b)[2], struct.unpack_from('i', b, 16)[0] == os.getpid(), struct.unpack_from('I', b, 20)[0]))
h = H(told)
def catch(s): a = A(h, (ctypes.c_ubyte * 128)(), 4, None); return c.sigaction(s, ctypes.byref(a), None)
def child(uid, f):
    p = os.fork()
    if p == 0:
        if uid: os.setuid(uid)
        f(); os._exit(0)
    return os.waitpid(p, 0)[1]
def each():
    for s in range(1, 32):
        if s in (9, 19): continue
        catch(s); os.kill(os.getpid(), s)
    print(os.getuid(), got, flush=True)
child(0, each); child(1234, each)
# not caught
def plain(s): s == 9 or S.signal(s, S.SIG_DFL); os.kill(os.getpid(), s)
print('not caught', [(s, child(1234, lambda: plain(s)) & 127) for s in range(1, 32) if s not in (19, 20, 21, 22)], flush=True)
def stops(s):
    p = os.fork()
    if p == 0: os.kill(os.getpid(), s); os._exit(7)
    r = os.waitpid(p, os.WUNTRACED)[1]
    if os.WIFSTOPPED(r): os.kill(p, 18); return 'stopped', os.WSTOPSIG(r), os.waitpid(p, 0)[1]
    return r
print('stops', stops(19), flush=True)
# the first of a space of its own is not hurt by what it sends itself
def first():
    r = []
    for s in (9, 10, 15, 19, 18): os.kill(os.getpid(), s); r.append(s)
    print('first', os.getpid(), r, flush=True)
def space():
    if c.unshare(0x20000000): print('no space'); return
    p = os.fork()
    if p == 0: first(); os._exit(0)
    print('space', os.waitpid(p, 0)[1], flush=True)
child(0, space)
# the registers: set, a handler that spoils them, and back. By hand, for no library keeps them
code = mmap.mmap(-1, 4096, prot=7)
def asm(b):
    code.seek(0); code.write(b); return ctypes.CFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long)(ctypes.addressof(ctypes.c_char.from_buffer(code)))
# vmovdqu ymm0,[rdi]; vmovdqu ymm15,[rdi+32]; mov r8,rsi; mov rdi,rdx; mov esi,12; mov eax,62; syscall; vmovdqu [r8],ymm0; vmovdqu [r8+32],ymm15; vzeroupper; ret
kill = asm(bytes.fromhex('c5fe6f07 c57e6f7f20 4989f0 4889d7 be0c000000 b83e000000 0f05 c4c17e7f00 c4417e7f7820 c5f877 c3'.replace(' ', '')))
def frame(s, i, u):
    fp = struct.unpack('Q', ctypes.string_at(u + 40 + 184, 8))[0]; b = ctypes.string_at(fp, 576 + 256)
    n, size = struct.unpack_from('I', b, 480)[0], struct.unpack_from('I', b, 468)[0]; on = struct.unpack_from('Q', b, 512)[0]
    seen.append((fp % 64, hex(struct.unpack_from('I', b, 464)[0]), size - n, hex(struct.unpack('I', ctypes.string_at(fp + n, 4))[0]), on & 7, b[160:176].hex(), b[400:416].hex(), b[576:592].hex(), b[816:832].hex(), b[528:576] == bytes(48), struct.unpack_from('H', b)[0], hex(struct.unpack_from('I', b, 24)[0])))
    if turn[0] == 1: ctypes.memset(fp + 160, 0x5a, 16); ctypes.memset(fp + 816, 0xa5, 16) # the program may write there
    if turn[0] == 2: ctypes.memset(fp + 512, 0, 8) # nothing in use
    if turn[0] == 3: ctypes.memset(fp + 512, 3, 1) # the upper halves are not
    if turn[0] == 4: ctypes.memset(fp + n, 0, 4) # the old registers alone
fh = H(frame); seen = []; turn = [0]
a = A(fh, (ctypes.c_ubyte * 128)(), 4, None); c.sigaction(12, ctypes.byref(a), None)
src = ctypes.create_string_buffer(bytes(range(1, 65)), 64); dst = ctypes.create_string_buffer(64)
alt = mmap.mmap(-1, 65536); base = ctypes.addressof(ctypes.c_char.from_buffer(alt))
class St(ctypes.Structure): _fields_ = [('p', ctypes.c_void_p), ('f', ctypes.c_int), ('n', ctypes.c_size_t)]
def go(): r = kill(src, dst, os.getpid()); return r, dst.raw.hex()
for t in range(5): turn[0] = t; seen.clear(); r = go(); print('frame', t, seen, r, flush=True)
# wherever the frame lies in its pages, also across one that is not there yet
turn[0] = 0; a = A(fh, (ctypes.c_ubyte * 128)(), 4 | 0x8000000, None); c.sigaction(12, ctypes.byref(a), None); ok = []
for k in range(0, 4096, 61 * 4):
    ctypes.memset(dst, 0, 64); c.madvise(ctypes.c_void_p(base), 65536, 4); st = St(base, 0, 65536 - 4096 + k); c.sigaltstack(ctypes.byref(st), None); seen.clear(); r = go(); ok.append((r[0], r[1] == src.raw.hex(), seen[0][3], seen[0][7], seen[0][8]))
print('everywhere', len(ok), set(ok), flush=True)
# a stack with no room behind it, and one that is read only
def narrow(n, prot):
    m = c.mmap; m.restype = ctypes.c_void_p; q = m(None, 32768, 3, 0x22, -1, 0); c.mprotect(ctypes.c_void_p(q), 16384, prot)
    st = St(q, 0, 16384 + n); c.sigaltstack(ctypes.byref(st), None); go()
print('no room', [child(0, lambda: narrow(n, prot)) & 127 for n in (64, 700, 2000, 8000) for prot in (0, 1)], flush=True)
