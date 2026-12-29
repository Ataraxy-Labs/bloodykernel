# whoever makes a user space of its own is master in there, and not of the machine. And what addresses at the very end of memory do to calls that add to them
import ctypes, errno, os, platform, resource, struct, sys, threading, time
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long; X = platform.machine() == 'x86_64'; S = ctypes.create_string_buffer
N = dict(unshare=272, prctl=157, clone3=435, mount=165, mknodat=259, settimeofday=164, clock_settime=227, swapon=167, sethostname=170, init_module=175, delete_module=176, quotactl=179, reboot=169, chroot=161, sched=144, nice=141, socket=41, prlimit=302, syslog=103, utimensat=280, futex=202, renameat2=316, ppid=110, sigaltstack=131) if X else \
    dict(unshare=97, prctl=167, clone3=435, mount=40, mknodat=33, settimeofday=170, clock_settime=112, swapon=224, sethostname=161, init_module=105, delete_module=106, quotactl=60, reboot=142, chroot=51, sched=119, nice=140, socket=198, prlimit=261, syslog=116, utimensat=88, futex=98, renameat2=276, ppid=173, sigaltstack=132)
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(N[n]), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def kid(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        try: os.write(w, repr(f()).encode())
        except BaseException as e: os.write(w, repr(e).encode())
        os._exit(0)
    os.close(w); s = os.waitpid(p, 0)[1]; o = os.read(r, 9999).decode(); os.close(r); return o if s == 0 else (o, s)
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
def opens(p):
    try: os.close(os.open(p, os.O_WRONLY)); return 'open'
    except OSError as e: return errno.errorcode[e.errno]
def tid():
    v = struct.pack('i', 4000) + bytes(4); a = S(v, 8); r = sc('clone3', struct.pack('11Q', 0, 0, 0, 0, 17, 0, 0, 0, ctypes.addressof(a), 1, 0), 88)
    if r == 0: os._exit(0)
    if isinstance(r, int): os.waitpid(r, 0); return 'made'
    return r
def tries():
    t = S(struct.pack('qq', int(time.time()), 0)); o = {}
    o['limit'] = sc('prlimit', 0, 7, struct.pack('QQ', 200, 200), 0); o['flusher'] = sc('prctl', 57, 1, 0, 0, 0); o['number'] = tid()
    o['mount'] = sc('mount', b'none', b'/tmp', b'tmpfs', 0, 0); o['block'] = sc('mknodat', -100, b'/tmp/r.b', 0o60600, 0xfe00); o['char'] = sc('mknodat', -100, b'/tmp/r.c', 0o20600, 0x103)
    o['time'] = sc('settimeofday', t, 0); o['clock'] = sc('clock_settime', 0, t); o['swap'] = sc('swapon', b'/tmp/none', 0); o['name'] = sc('sethostname', b'x', 1)
    o['module'] = sc('init_module', 0, 0, b''); o['unload'] = sc('delete_module', b'none', 0); o['reboot'] = sc('reboot', 1, 2, 3); o['chroot'] = sc('chroot', b'/')
    o['realtime'] = sc('sched', 0, 1, struct.pack('i', 5)); o['sooner'] = sc('nice', 0, 0, -5); o['raw'] = sc('socket', 2, 3, 1); o['log'] = sc('syslog', 5, 0, 0)
    o['sysrq'] = opens('/proc/sysrq-trigger'); o['caches'] = opens('/proc/sys/vm/drop_caches'); return o
def who(uid):
    def f():
        resource.setrlimit(resource.RLIMIT_NOFILE, (100, 100))
        if uid: os.setgroups([]); os.setgid(uid); os.setuid(uid)
        return sc('unshare', 0x10000000), tries()
    return f
T('root in a space of its own', lambda: kid(who(0)))
T('anybody in a space of its own', lambda: kid(who(1234)))
def plain(): os.setgroups([]); os.setgid(1234); os.setuid(1234); resource.setrlimit(resource.RLIMIT_NOFILE, (100, 100)); return tries()
T('anybody', lambda: kid(plain))
def others():
    q = os.fork()
    if q == 0: time.sleep(9); os._exit(0)
    os.setgroups([]); os.setgid(1234); os.setuid(1234); o = [sc('nice', 0, q, 5), sc('nice', 0, q, -5), sc('nice', 0, 0, 3), sc('nice', 0, 0, 2), sc('nice', 0, 999999, 2)]; return o, os.getpriority(0, q)
def renice():
    p = os.getpid(); r = others(); os.system('true'); return r
T('the turns of others', lambda: kid(renice))
def white(): os.setgroups([]); os.setgid(1234); os.setuid(1234); os.makedirs('/tmp/r.w', exist_ok=True); os.chdir('/tmp/r.w'); open('a', 'w').close(); r = sc('renameat2', -100, b'a', -100, b'b', 4); s = os.stat('a'); return r, oct(s.st_mode), s.st_rdev, os.path.exists('b')
T('a hole left behind by anybody', lambda: kid(white))
def ends():
    open('/tmp/r.t', 'w').close(); far = [2**64 - 8, 2**64 - 16, 2**64 - 24, 2**64 - 1, 2**63, 2**47 - 8]; F = lambda n, *a: sc(n, *[x if not isinstance(x, int) or x < 2**63 else x - 2**64 for x in a])
    o = [[F('utimensat', -100, b'/tmp/r.t', x, 0) for x in far], [F('clock_settime', 0, x) for x in far], [F('prlimit', 0, 7, x, 0) for x in far], [F('sigaltstack', x, 0) for x in far]]
    omit = struct.pack('4q', 0, 0x3ffffffe, 0, 0x3ffffffe); return o + [sc('utimensat', -100, b'/tmp/none', omit, 0), sc('utimensat', -100, b'/tmp/none', struct.pack('4q', 0, 2000000000, 0, 0), 0), sc('utimensat', -100, b'/tmp/r.t', struct.pack('4q', 0, 2000000000, 0, 0), 0)]
T('addresses at the end', lambda: kid(ends))
