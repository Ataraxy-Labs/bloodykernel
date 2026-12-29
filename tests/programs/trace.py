# debuggers (ptrace). Prints the same on Linux and on Bloody Kernel.
import ctypes, os, struct, errno, signal, time, mmap, sys, threading
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
S = ctypes.create_string_buffer
def pt(op, pid, addr=0, data=0): return sc(117, op, pid, addr, data)
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
def fork(f):
    p = os.fork()
    if p == 0:
        try: f()
        except BaseException as e: print('kid', repr(e), flush=True)
        finally: os._exit(7)
    return p
WALL = 0x40000000
def st(s):
    if s == 0xffff: return 'went'
    if s & 0xff == 0x7f: return f'stop {s>>8&255}' + (f' event {s>>16}' if s >> 16 else '')
    return f'exit {s>>8}' if s & 127 == 0 else f'killed {s&127}'
def w(p, o=0): q, s = os.waitpid(p, WALL | o); return st(s) if q == p else (0 if q == 0 else ('other', st(s)))
def regs(p, kind=1, n=216):
    b = S(n); v = S(struct.pack('QQ', ctypes.addressof(b), n), 16); r = pt(0x4204, p, kind, v); return b.raw[:struct.unpack('QQ', v.raw)[1]] if r == 0 else r
def setregs(p, raw, kind=1): b = S(raw, len(raw)); return pt(0x4205, p, kind, S(struct.pack('QQ', ctypes.addressof(b), len(raw)), 16))
def R(p): return list(struct.unpack('27Q', regs(p)))
def nr(p): return struct.unpack('q', struct.pack('Q', R(p)[15]))[0]
def setnr(p, n): r = R(p); r[15] = n & (1 << 64) - 1; return setregs(p, struct.pack('27Q', *r))
def info(p):
    b = S(128); r = pt(0x4202, p, 0, b); return struct.unpack('iii', b.raw[:12])[::2] if r == 0 else r
def msg(p): b = S(8); pt(0x4201, p, 0, b); return struct.unpack('Q', b.raw)[0]
def sysinfo(p):
    b = S(96); r = pt(0x420e, p, 96, b)
    if isinstance(r, str): return r
    k = b.raw[0]; a = hex(struct.unpack('I', b.raw[4:8])[0])
    if k in (1, 3): return ['enter', '', 'filter'][k-1], a, struct.unpack('Q', b.raw[24:32])[0], struct.unpack('Q', b.raw[32:40])[0], *((struct.unpack('I', b.raw[80:84])[0],) if k == 3 else ())
    return ('leave', r, struct.unpack('q', b.raw[24:32])[0], b.raw[32]) if k == 2 else ('none', r)
def me(): assert pt(0, 0) == 0; os.kill(os.getpid(), 19)
code = mmap.mmap(-1, 4096, prot=7); base = ctypes.addressof(ctypes.c_char.from_buffer(code))
def asm(w_): code[:len(w_)] = w_; return ctypes.CFUNCTYPE(L, L, L)(base)
svc = lambda n: 0xd2800008 | n << 5
page = mmap.mmap(-1, 4096, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS); at = ctypes.addressof(ctypes.c_char.from_buffer(page)); page[:16] = b'the watched word'

def basic():
    f = asm(bytes([0xb8, 39, 0, 0, 0, 15, 5, 0xc3]))
    def kid(): me(); f(5, 6); os._exit(page[0])
    p = fork(kid); o = [w(p), info(p), sysinfo(p)]; v = S(8); o += [pt(1, p, at, v), v.raw, pt(4, p, at, struct.unpack('Q', b'Z' * 8)[0]), pt(1, p, 8, v), pt(1, p, at+1, v), v.raw]
    o += [pt(7, p, 0, 99), pt(9999, p), pt(0x4200, p, 0, 1 << 30), pt(16, p), pt(0x4206, p, 0, 0), pt(0x4207, p), pt(0x4208, p), pt(7, p), pt(7, p), w(p), pt(7, p)]; return o
T('start, look, change', basic)
def calls(good):
    f = asm(bytes([0xb8, 39, 0, 0, 0, 15, 5, 0xc3]))
    def kid(): me(); f(5, 6); os._exit(3)
    p = fork(kid); w(p); pt(0x4200, p, 0, good); o = []
    for _ in range(400):
        pt(24, p); s = w(p)
        if not s.startswith('stop'): o.append(s); break
        r = R(p); n = nr(p)
        if r[16] - base == 7: i = sysinfo(p); o.append((s, info(p), msg(p), n, r[10] if i[0] != "leave" else "", r[16] - base, i[0], i[1:] if i[0] != 'leave' else (i[1], i[2] == p, i[3])))
    return o
T('calls', lambda: calls(1)); T('calls, plain', lambda: calls(0))
def change():
    f = asm(bytes([0xb8, 39, 0, 0, 0, 15, 5, 0xc3])); got = []
    def kid(): me(); a = f(5, 6); b = f(5, 6); d = f(5, 6); print('  kid', a, b, d == os.getpid() + 100000, flush=True); os._exit(3)
    p = fork(kid); w(p); k = 0; ent = True
    while True:
        pt(24, p); s = w(p)
        if not s.startswith('stop'): return s
        r = R(p)
        if not base <= r[16] < base + 64: continue
        k += 1
        if k == 1: got = setnr(p, -1); r[10] = 77; setregs(p, struct.pack('27Q', *r))
        if k == 3: setnr(p, 9999)
        if k == 6: r[10] += 100000; setregs(p, struct.pack('27Q', *r))
T('change a call', change)
def emu():
    f = asm(bytes([0xb8, 39, 0, 0, 0, 15, 5, 0xc3]))
    def kid(): me(); a = f(5, 6); os._exit(3 if a == 5 else 4)
    p = fork(kid); w(p); n = 0
    while True:
        pt(24, p); w(p)
        if R(p)[16] - base == 7: break
    return w(p) if pt(8, p) else (w(p), pt(8, p))
T('kill', emu)
def step():
    f = asm(bytes([0xb8,1,0,0,0, 0x83,0xc0,1, 0xb8,186,0,0,0, 15,5, 0xcc, 0xb8,42,0,0,0, 0xc3])); cont = 0
    def kid(): signal.signal(5, signal.SIG_DFL); me(); os._exit(f(1, 2))
    p = fork(kid); w(p); g = R(p); v = S(8); o = []
    pt(1, p, base, v); old = struct.unpack('Q', v.raw)[0]; pt(4, p, base, old & ~0xff | 0xcc); pt(7, p); o += [w(p), info(p), R(p)[16] - base]; pt(4, p, base, old); r = R(p); r[16] = base; setregs(p, struct.pack('27Q', *r))
    for _ in range(5): pt(9, p); o.append((w(p), info(p), R(p)[16] - base, R(p)[10] if _ < 2 else ''))
    pt(7, p); o += [w(p), info(p)]; b = S(128); pt(0x4202, p, 0, b); o.append(struct.unpack('Q', b.raw[16:24])[0] - base); o += [pt(7, p), w(p)]; return o
T('one instruction at a time', step)
def signals():
    def kid():
        got = []; signal.signal(10, lambda *a: got.append(10)); signal.signal(12, lambda *a: got.append(12)); signal.signal(15, signal.SIG_IGN); me()
        for s in (10, 10, 15, 10): os.kill(os.getpid(), s)
        os._exit(sum(got))
    p = fork(kid); o = [w(p)]; pt(7, p); o += [w(p), info(p)]; pt(7, p, 0, 10); o.append(w(p)); pt(7, p, 0, 0); o.append(w(p)); pt(7, p, 0, 15); o.append(w(p)); pt(7, p, 0, 12); o.append(w(p)); return o
T('signals', signals)
def siginfo():
    def kid(): signal.pthread_sigmask(0, [12]); me(); r = signal.sigwaitinfo([12]); os._exit(r.si_status & 63 if 0 else (r.si_pid == 4242) + 2 * (r.si_code == -1))
    p = fork(kid); w(p); m = S(8); o = [pt(0x420a, p, 8, m), struct.unpack('Q', m.raw)[0], pt(0x420a, p, 4, m)]; os.kill(p, 12); b = S(128*3); o += [pt(0x4209, p, struct.pack('QII', 0, 1, 3), b), struct.unpack('i', b.raw[:4])[0], pt(0x4209, p, struct.pack('QII', 0, 0, 3), b), pt(0x420b, p, 8, struct.pack('Q', 0)), pt(7, p), w(p), info(p)]
    b = S(128); pt(0x4202, p, 0, b); o += [struct.unpack('I', b.raw[16:20])[0] == os.getpid(), pt(0x4203, p, 0, struct.pack('iiiiii', 10, 0, -1, 0, 4242, 0) + bytes(104)), info(p), pt(7, p, 0, 9), w(p)]; return o
T('signal details', siginfo)
def handler_step():
    f = asm(bytes([0x90, 0xc3]))
    def kid(): c.signal(10, ctypes.c_void_p(base)); me(); os.kill(os.getpid(), 10); os._exit(1)
    p = fork(kid); w(p); pt(7, p); w(p); pt(9, p, 0, 10); o = [w(p), info(p), R(p)[16] - base, R(p)[14]]; pt(9, p); o += [w(p), info(p), R(p)[16] - base, pt(7, p), w(p)]; return o
T('step into a handler', handler_step)
def regsets():
    p = fork(me); w(p); fp = regs(p, 2, 512); o = [len(regs(p)), len(fp), len(regs(p, 0x202, 4096)), len(regs(p, 1, 80)), regs(p, 1, 81), regs(p, 0x777, 8), nr(p)]; new = bytes(range(16)) + fp[16:]; o += [setregs(p, new, 2), regs(p, 2, 512)[:16] == new[:16]]
    r = R(p); r[17] = 5; o.append(setregs(p, struct.pack('27Q', *r))); os.kill(p, 9); o.append(w(p)); return o
T('registers', regsets)
def events():
    def kid():
        me(); q = os.fork()
        if q == 0: os._exit(4)
        os.waitpid(q, 0); os.posix_spawn('/bin/true', ['true'], {}); os.wait(); t = threading.Thread(target=lambda: None); t.start(); t.join(); os.execv('/bin/true', ['true'])
    p = fork(kid); w(p); pt(0x4200, p, 0, 0x7f | 0x100000); o = {}; names = {p: 'A'}; ev = []; pt(7, p); 
    while names:
        q, s = os.waitpid(-1, WALL)
        if q not in names: names[q] = 'BCDEFG'[len(ev and set(x[0] for x in ev)) - 1] if 0 else f'kid{len(o)}'; o[q] = 1
        x = st(s); m = msg(q) if s >> 16 else ''
        if s >> 16 in (1, 2, 3, 5): m = 'pid'
        if s >> 16 == 4: m = 'old pid'
        ev.append((names[q], x, m)); sig = 0
        if not x.startswith('stop'): del names[q]; continue
        if s >> 16 == 0 and s >> 8 & 255 not in (5, 19): sig = s >> 8 & 255
        pt(7, q, 0, sig)
    return [[(a, b) for n, a, b in ev if n == k] for k in ('A', 'kid0', 'kid1', 'kid2')]
T('events', events)
def exec_plain():
    p = fork(lambda: (me(), os.execv('/bin/true', ['true']))); o = [w(p)]; pt(7, p); o += [w(p), info(p), pt(17, p), w(p)]; return o
T('exec without options', exec_plain)
def attach():
    r, x = os.pipe(); p = fork(lambda: (os.write(x, b'x'), time.sleep(.3), os._exit(8))); os.read(r, 1); time.sleep(.03); o = [pt(7, p), pt(16, p), w(p), info(p), f'TracerPid:\t{os.getpid()}' in open(f'/proc/{p}/status').read(), open(f'/proc/{p}/stat').read().split()[2], nr(p)]; t = time.time(); o += [pt(17, p), w(p), 'TracerPid:\t0' in open('/proc/self/status').read(), time.time() - t < .5, pt(16, os.getpid()), pt(16, 999999)]; return o
T('attach', attach)
def restart(req, sig_, handler, flags=0):
    r, x = os.pipe(); r2, x2 = os.pipe()
    def kid():
        if handler: signal.signal(10, lambda *a: None); signal.siginterrupt(10, flags)
        os.write(x, b'x')
        if req == 'read': b = S(4); n = c.read(r2, b, 4); os._exit(n & 255 if n >= 0 else ctypes.get_errno() + 100)
        ts = S(struct.pack('qq', 0, 150000000)); t = time.monotonic(); n = sc(101, ts, 0); os._exit(1 if n == 'EINTR' else 2 if .14 < time.monotonic() - t < .3 else 3)
    p = fork(kid); os.read(r, 1); time.sleep(.03); o = [pt(0x4206, p, 0, 1)]; os.kill(p, 10); o.append(w(p)); a = R(p); o.append((nr(p), a[10] if a[10] < 100 else '', a[15] == nr(p)))
    if req == 'read': os.write(x2, b'abc')
    pt(24, p, 0, sig_)
    for _ in range(3):
        s = w(p); o.append((s, sysinfo(p)[0], nr(p)) if s.startswith('stop') else s); 
        if not s.startswith('stop'): return o
        pt(24, p)
    pt(0x4207, p); 
    while True:
        s = w(p)
        if not s.startswith('stop'): return o + [s]
        pt(7, p)
T('cut short, no signal', lambda: restart('read', 0, True)); T('cut short, handler', lambda: restart('read', 10, True, True)[-1]); T('cut short, goes on', lambda: restart('read', 10, True, False)[-1]); T('sleep goes on', lambda: restart('sleep', 0, True)); T('sleep, handler', lambda: restart('sleep', 10, True)[-1])
def cut_exit():
    r, x = os.pipe(); p = fork(lambda: (me(), os.write(x, b'x'), time.sleep(.1), os._exit(6))); w(p); pt(0x4200, p, 0, 1); k = 0
    while True:
        pt(24, p); w(p); i = sysinfo(p)
        if i[0] == 'enter' and i[2] in (35, 230): break
    pt(24, p); time.sleep(.02); os.kill(p, 10); o = [w(p), sysinfo(p)]; pt(24, p); o.append(w(p)); pt(24, p); o += [w(p), sysinfo(p)[2]]; pt(24, p); o += [w(p), sysinfo(p)]; pt(7, p); o.append(w(p)); return o
T('what a cut call says', cut_exit)
def seize():
    p = fork(lambda: (time.sleep(.4), os._exit(8))); time.sleep(.03); o = [pt(0x4206, p, 0, 1), w(p, 1), pt(0x4207, p), w(p), info(p), pt(7, p)]; os.kill(p, 19); o += [w(p), info(p), pt(7, p, 0, 19), w(p), info(p), pt(0x4208, p), pt(1, p, at, 0), w(p, 1)]; os.kill(p, 18); 
    for _ in range(6):
        z = w(p); o.append((z, info(p)))
        if not z.startswith('stop'): break
        pt(7, p, 0, 18 if z == 'stop 18' else 0)
    return o
T('seize', seize)
def group():
    p = fork(lambda: (me(), time.sleep(.1), os._exit(8))); o = [w(p)]; pt(7, p, 0, 19); o += [w(p), info(p), pt(7, p), w(p)]; return o
T('group stop', group)
def threads():
    def kid():
        ev = threading.Event(); ts = [threading.Thread(target=ev.wait) for _ in range(2)]; [t.start() for t in ts]; me(); ev.set(); [t.join() for t in ts]; os._exit(5)
    p = fork(kid); o = [w(p)]; t = sorted(int(x) for x in os.listdir(f'/proc/{p}/task')); o.append(len(t))
    for q in t[1:]: o += [pt(0x4206, q, 0, 0), pt(0x4207, q), w(q)]
    for q in t: pt(7, q)
    o += [w(q)[:4] for q in t[1:]] + [w(p)]; return o
T('threads', threads)
def other():
    r, x = os.pipe(); r2, x2 = os.pipe(); p = fork(lambda: (os.read(r, 1), os._exit(9)))
    def dbg(): pt(0x4206, p, 0, 0); os.write(x2, b'k'); s = w(p); time.sleep(.05); os.write(x2, s.encode())
    d = fork(dbg); os.read(r2, 1); os.write(x, b'x'); q = os.waitpid(p, 0); o = [os.read(r2, 50), st(q[1])]; os.waitpid(d, 0)
    p = fork(lambda: time.sleep(5)); d = fork(lambda: (pt(0x4206, p, 0, 0x100000), os._exit(0))); os.waitpid(d, 0); o.append(st(os.waitpid(p, 0)[1])); return o
T('somebody else watches', other)
def waitid():
    p = fork(me); a = os.waitid(os.P_PID, p, os.WSTOPPED | os.WNOWAIT); b = os.waitid(os.P_PID, p, os.WSTOPPED); d = os.waitid(os.P_PID, p, os.WSTOPPED | os.WNOHANG); pt(0x4200, p, 0, 0x40); pt(7, p); e = os.waitid(os.P_PID, p, os.WEXITED | os.WSTOPPED); pt(7, p); g = os.waitid(os.P_PID, p, os.WEXITED); return [(z.si_code, z.si_status) if z else z for z in (a, b, d, e, g)]
T('waitid', waitid)
def chld():
    got = []; signal.signal(17, lambda *a: got.append(1)); p = fork(me); o = [w(p), len(got)]; pt(7, p); o += [w(p), len(got)]; signal.signal(17, signal.SIG_DFL); return o
T('SIGCHLD', chld)
def mem():
    ro = mmap.mmap(-1, 4096, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS); a = ctypes.addressof(ctypes.c_char.from_buffer(ro)); ro[:4] = b'read'; c.mprotect(ctypes.c_void_p(a), 4096, 1)
    p = fork(lambda: (me(), os._exit(ro[0]))); w(p); f = os.open(f'/proc/{p}/mem', os.O_RDWR); o = [os.pread(f, 16, at), os.pwrite(f, b'X', a), os.pread(f, 4, a), ro[:4]]
    try: os.pread(f, 4, 4096)
    except OSError as e: o.append(errno.errorcode[e.errno])
    o += [os.lseek(f, at + 4, 0) == at + 4, os.read(f, 7), oct(os.stat(f'/proc/{p}/mem').st_mode), pt(7, p), w(p)]; return o
T('memory as a file', mem)
def seccomp():
    def kid():
        me(); c.prctl(38, 1, 0, 0, 0); f = [(0x20, 0, 0, 0), (0x15, 0, 1, 39), (6, 0, 0, 0x7ff00000 | 55), (6, 0, 0, 0x7fff0000)]; b = S(b''.join(struct.pack('HBBI', *x) for x in f)); c.prctl(22, 2, struct.pack('HxxxxxxQ', 4, ctypes.addressof(b)), 0, 0); a = sc(172); os._exit(1 if a == 77 else 2 if a == 'ENOSYS' else 3)
    p = fork(kid); w(p); pt(0x4200, p, 0, 0x81); pt(7, p); o = [w(p), msg(p), info(p), sysinfo(p)[:4:3] if 0 else sysinfo(p)[0], sysinfo(p)[2], sysinfo(p)[4]]; setnr(p, -1); r = R(p); r[10] = 77; setregs(p, struct.pack('27Q', *r)); pt(7, p); o.append(w(p)); p = fork(kid); w(p); pt(7, p); o.append(w(p)); return o
T('a filter asks', seccomp)
def own():
    p = fork(me); w(p); v = S(8); b = S(512); o = []
    for k in (8 * 16, 8 * 15, 8 * 17, 848, 920, 928, 4): r = pt(3, p, k, v); o.append((r, struct.unpack('Q', v.raw)[0] == R(p)[k // 8] if k < 216 else v.raw))
    o += [pt(6, p, 8 * 10, 12345), R(p)[10], pt(6, p, 8 * 17, 5), pt(6, p, 8 * 21, 1 << 63), pt(6, p, 848, 0), pt(6, p, 4, 0), pt(6, p, 928, 0)]
    g = S(216); o += [pt(12, p, 0, g), list(struct.unpack('27Q', g.raw)) == R(p), pt(13, p, 0, g), pt(14, p, 0, b), b.raw[:2], b.raw[24:28], pt(15, p, 0, b), pt(30, p, ctypes.addressof(v), 0x1003), struct.unpack('Q', v.raw)[0] == R(p)[21], pt(25, p, 5, v), pt(21, p, 0, 1), pt(33, p, 0, 99)]
    x = regs(p, 0x202, 4096); o += [struct.unpack('Q', x[464:472])[0] & 7, setregs(p, x, 0x202), setregs(p, x[:512], 0x202)]; os.kill(p, 9); o.append(w(p)); return o
T('what only x86 asks', own)
