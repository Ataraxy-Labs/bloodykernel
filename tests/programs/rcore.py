# The file a program that crashed leaves behind, and who gets one. The settings of the whole machine are only read here.
import ctypes, os, errno, struct, resource, signal, socket, time, tempfile
L = ctypes.CDLL(None, use_errno=True)
def e(r): return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
D = tempfile.mkdtemp(); os.chdir(D); os.chmod(D, 0o777); A = 'aarch64' in os.uname().machine
def crash(s, limit=1 << 30, before=lambda: None, f=lambda s: os.kill(os.getpid(), s)):
    p = os.fork()
    if p == 0:
        resource.setrlimit(resource.RLIMIT_CORE, (limit, limit)); before(); f(s); time.sleep(1); os._exit(3)
    st = os.waitpid(p, 0)[1]; n = [x for x in sorted(os.listdir('.')) if x.startswith('core')]
    return st & 127, st >> 7 & 1, n, p
def drop():
    for x in os.listdir('.'):
        if x.startswith('core'): os.unlink(x)
for s in range(1, 32):
    if s in (17, 18, 19, 20, 21, 22, 23, 28): continue
    def quiet(s=s):
        if s not in (9, 19): signal.signal(s, signal.SIG_DFL)
    r = crash(s, before=quiet); print(s, r[0], r[1], len(r[2])); drop()
print('no limit set', crash(6, 0)[:3], crash(6, 4095)[:3]); print('small', crash(6, 8192)[1:2]); drop()
print('not to be looked at', crash(6, before=lambda: L.prctl(4, 0, 0, 0, 0))[:3]); drop()
os.mkdir('no'); os.chmod('no', 0o755)
def away(): os.setresuid(1000, 1000, 1000); L.prctl(4, 1, 0, 0, 0); os.chdir('no')
print('may not write there', crash(6, before=away)[:3], os.listdir('no')); drop()
def user(): os.setresgid(1000, 1000, 1000); os.setresuid(1000, 1000, 1000); L.prctl(4, 1, 0, 0, 0)
print('of a user', crash(6, before=user)[:3], (lambda t: (oct(t.st_mode), t.st_uid, t.st_gid))(os.stat('core')))
print('over an old one', crash(6)[1:3], os.stat('core').st_uid); drop()
os.symlink('there', 'core'); print('through a link', crash(6)[:2], os.path.exists('there'), os.path.islink('core')); drop()
os.mkdir('core'); print('a folder', crash(6)[:2]); os.rmdir('core')
mark = b'only in the memory of the crashed one'
def fill():
    global keep; keep = ctypes.create_string_buffer(mark + b'!' * 9); L.prctl(15, b'crashed', 0, 0, 0)
    import threading; threading.Thread(target=lambda: time.sleep(5), daemon=True).start(); time.sleep(.1)
r = crash(11, before=fill); b = open('core', 'rb').read(); drop()
def parse(b):
    h = struct.unpack('<16sHHIQQQIHHHHHH', b[:64]); print('head', h[0][:7], h[1], h[2] in (183, 62), h[8:10], h[10] > 5)
    ph = [struct.unpack('<IIQQQQQQ', b[h[5] + i * 56:h[5] + i * 56 + 56]) for i in range(h[10])]; n = b[ph[0][2]:ph[0][2] + ph[0][5]]; notes = []
    while n:
        a, d, k = struct.unpack('<III', n[:12]); a4 = (a + 3) // 4 * 4; notes.append((k, n[12:12 + a - 1], n[12 + a4:12 + a4 + d])); n = n[12 + a4 + (d + 3) // 4 * 4:]
    return ph, notes
ph, notes = parse(b); want = [x for x in notes if x[0] in (1, 2, 3, 6, 0x53494749, 0x46494c45)]
print('notes', [(hex(k), n, len(d) if k in (1, 2, 3, 0x53494749) else len(d) > 0) for k, n, d in want])
one, two = [d for k, n, d in notes if k == 1][:2]; print('first', struct.unpack('<iii', one[:12]), struct.unpack('<h', one[12:14]), struct.unpack('<iiii', one[32:48])[0] == r[3], struct.unpack('<i', two[32:36])[0] > r[3])
ps = [d for k, n, d in notes if k == 3][0]; print('who', struct.unpack('<IIi', ps[16:28])[:2], struct.unpack('<i', ps[24:28])[0] == r[3], ps[40:56].rstrip(b'\0'), b'python3' in ps[56:])
si = [d for k, n, d in notes if k == 0x53494749][0]; print('signal', struct.unpack('<iii', si[:12]))
load = ph[1:]; inside = lambda a: any(p[3] <= a < p[3] + p[6] for p in load)
regs = struct.unpack(f'<{(len(one) - 120) // 8}Q', one[112:-8]); print('pc and stack are inside', inside(regs[32] if A else regs[16]), inside(regs[31] if A else regs[19]))
print('memory', all(p[0] == 1 for p in load), all(p[2] % 4096 == 0 for p in load), mark + b'!' in b, len(b) == load[-1][2] + load[-1][5], any(b[p[2]:p[2] + 4] == b'\x7fELF' for p in load if p[5]))
f = [d for k, n, d in notes if k == 0x46494c45][0]; n, pg = struct.unpack('<QQ', f[:16]); print('files', pg, n > 3, any(b'python3' in x for x in f[16 + 24 * n:].split(b'\0')), len(f[16 + 24 * n:].split(b'\0')) == n + 1)
print('fault', crash(11, f=lambda s: ctypes.string_at(8))[:2]); drop()
import mmap
def hidden():
    global a, b; a = mmap.mmap(-1, 8192, mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS); b = mmap.mmap(-1, 12288, mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS, mmap.PROT_READ | mmap.PROT_WRITE); a[0] = b[0] = 1; a.madvise(16); b.madvise(16); b.madvise(17)
    open('where', 'w').write(' '.join(str(ctypes.addressof(ctypes.c_char.from_buffer(x))) for x in (a, b)))
crash(6, before=hidden); d = open('core', 'rb').read(); h = struct.unpack('<16sHHIQQQIHHHHHH', d[:64]); at = [int(x) for x in open('where').read().split()]
ph = [struct.unpack('<IIQQQQQQ', d[h[5] + i * 56:h[5] + i * 56 + 56]) for i in range(1, h[10])]
print('kept out', [[p[5] > 0 for p in ph if p[3] <= x < p[3] + p[6]] for x in at]); drop()
# other small things
def ow(*a): return e(L.fchownat(*a))
open('f', 'w').close(); print('chown', [ow(-100, b'f', 0, 0, x) for x in (0, 0x100, 0x1000, 0x1100, 1, 0x200, 9999)], ow(-100, b'none', 0, 0, 9999), ow(77, None, 0, 0, 9999), ow(-100, b'', 0, 0, 0x1000), ow(-100, b'', 0, 0, 0), ow(os.open('f', 0), b'', 0, 0, 0x1000), ow(77, b'', 0, 0, 0x1000), ow(77, b'f', 0, 0, 0x1000))
v = (ctypes.c_int * 2)(); out = []
for a in (0, 1, 2, 10, 16, 77):
    for t in (0, 1, 2, 3, 4, 5, 6, 10, 11, 75):
        for c in (0, 1, 6, 17, 58, 200):
            if a in (2, 10) and (t in (5,) or c == 200 or t == 1 and c == 17 and 0): continue
            r = e(L.socketpair(a, t, c, v)); out.append(r)
            if r == 0: os.close(v[0]); os.close(v[1])
    print('pair', a, out); out = []
s = socket.socketpair(); u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); u.setblocking(False); iov = struct.pack('PN', ctypes.addressof(ctypes.create_string_buffer(9)), 9); io = ctypes.create_string_buffer(iov); ad = ctypes.create_string_buffer(200)
for q in (u, s[0]):
    q.setblocking(False); print('name of', [e(L.recvmsg(q.fileno(), ctypes.create_string_buffer(struct.pack('PiiPNPNi', a, n, 0, ctypes.addressof(io), k, 0, 0, 0)), 0)) for a, n, k in ((ctypes.addressof(ad), 128, 1), (ctypes.addressof(ad), 500, 1), (ctypes.addressof(ad), -1, 1), (0, -1, 1), (ctypes.addressof(ad), 0, 1), (ctypes.addressof(ad), 128, 1025))])
