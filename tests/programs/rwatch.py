# who may look into whom: every file and link of /proc/PID, and the calls that ask the same question
import ctypes, os, errno, signal, struct, stat, time
L = ctypes.CDLL(None, use_errno=True); L.syscall.restype = ctypes.c_long; l = ctypes.c_long; arm = os.uname().machine == 'aarch64'
N = dict(kcmp=272, rv=270, wv=271, robust=100, ptrace=117) if arm else dict(kcmp=312, rv=310, wv=311, robust=274, ptrace=101)
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a): ctypes.set_errno(0); r = L.syscall(l(N[n]), *[l(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def e(f):
    try: return f()
    except OSError as x: return errno.errorcode[x.errno]
def child(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try: os.write(w, repr(f()).encode())
        except BaseException as x: os.write(w, repr(x).encode())
        os._exit(0)
    os.close(w); d = b''
    while x := os.read(r, 65536): d += x
    os.close(r); os.waitpid(p, 0); return d.decode()
def be(ids): os.setgroups([]); os.setresgid(*ids[1]); os.setresuid(*ids[0])
def three(a): return ((a,) * 3, (a,) * 3)
word = ctypes.create_string_buffer(b'secret!!', 16); at = ctypes.addressof(word)
def victim(ids, dump):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        if ids: be(ids)
        if dump is not None: L.prctl(4, dump, 0, 0, 0)
        os.write(w, b'x')
        while True: time.sleep(9)
    os.read(r, 1); os.close(r); os.close(w); return p
def rd(p):
    f = os.open(p, os.O_RDONLY)
    try: return len(os.read(f, 64)) >= 0 and 'ok'
    finally: os.close(f)
def rdl(p): os.readlink(p); return 'ok'
def look(v, ids):
    P = f'/proc/{v}/'
    def go():
        if ids: be(ids)
        o = {n: e(lambda: rd(P + n)) for n in 'environ auxv maps smaps smaps_rollup io syscall personality pagemap status stat cmdline comm limits mounts mountinfo cgroup statm wchan uid_map oom_score_adj'.split()}
        o.update({'link ' + n: e(lambda: rdl(P + n)) for n in 'root cwd exe fd/0 ns/mnt ns/user ns/net ns/pid_for_children'.split()})
        o['through root'] = e(lambda: os.stat(P + 'root/etc') and 'ok'); o['through cwd'] = e(lambda: os.stat(P + 'cwd/.') and 'ok'); o['open exe'] = e(lambda: rd(P + 'exe')); o['open ns'] = e(lambda: os.close(os.open(P + 'ns/mnt', 0)) or 'ok')
        o['stat ns'] = e(lambda: os.stat(P + 'ns/mnt') and 'ok'); o['lstat root'] = e(lambda: os.lstat(P + 'root') and 'ok'); o['list fd'] = e(lambda: len(os.listdir(P + 'fd')) > 0)
        o['task root'] = e(lambda: rdl(P + f'task/{v}/root')); o['mem'] = e(lambda: os.close(os.open(P + 'mem', os.O_RDWR)) or 'ok')
        b = ctypes.create_string_buffer(16); m = ctypes.create_string_buffer(struct.pack('2Q', ctypes.addressof(b), 8), 16); t = ctypes.create_string_buffer(struct.pack('2Q', at, 8), 16)
        o['vm read'] = sc('rv', v, m, 1, t, 1, 0); o['vm write'] = sc('wv', v, t, 1, t, 1, 0); r = sc('kcmp', v, v, 1, 0, 0); o['kcmp'] = r; h = ctypes.create_string_buffer(8); n = ctypes.create_string_buffer(8); o['robust'] = sc('robust', v, h, n)
        r = sc('ptrace', 0x4206, v, 0, 0); o['seize'] = r
        return o
    return child(go)
who = {'root': None, '1000': three(1000), '2000': three(2000), '1000 saved 0': ((1000, 1000, 0), (1000,) * 3), '1000 group 2000': ((1000,) * 3, (2000,) * 3)}
for a in who:
    for d in (None, 1, 0):
        if d is None and a not in ('root', '1000'): continue
        for b in who:
            v = victim(who[a], d); r = look(v, who[b]); os.kill(v, 9); os.waitpid(v, 0)
            print(f'{b} at {a} dump {d}', r, flush=True)
def weak(caps, keep):
    # root that gave rights away looks at a root that has them all, and at itself
    v = victim(None, None)
    def go():
        h = ctypes.create_string_buffer(struct.pack('Ii', 0x20080522, 0), 8); L.capset(h, ctypes.create_string_buffer(struct.pack('6I', caps, caps, 0, 0, 0, 0), 24))
        return [e(lambda: rdl(f'/proc/{v}/root')), e(lambda: rd(f'/proc/{v}/environ')), e(lambda: rd(f'/proc/{v}/maps')), e(lambda: os.stat(f'/proc/{v}/root/etc') and 'ok'), sc('ptrace', 0x4206, v, 0, 0), e(lambda: rdl('/proc/self/root')), e(lambda: rd('/proc/self/environ'))]
    r = child(go); os.kill(v, 9); os.waitpid(v, 0); return r
print('no rights', weak(0, 0)); print('only files', weak(2, 0))
v = os.fork()
if v == 0: time.sleep(99)
for n in sorted(os.listdir(f'/proc/{v}')):
    if n in 'environ auxv maps smaps smaps_rollup io syscall personality pagemap status stat cmdline comm limits mounts mountinfo cgroup statm wchan uid_map gid_map setgroups oom_score_adj oom_adj oom_score mem fd fdinfo ns task root cwd exe clear_refs timerslack_ns coredump_filter schedstat timens_offsets projid_map'.split(): print(n, stat.filemode(os.lstat(f'/proc/{v}/{n}').st_mode))
os.kill(v, 9); os.waitpid(v, 0)
