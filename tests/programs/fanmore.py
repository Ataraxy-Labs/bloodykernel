# fanotify's newer sides: process descriptors, target ids, one event for a rename, error codes, mounts, /proc. Prints the same on Linux and on Bloody Kernel.
import ctypes, os, struct, errno, tempfile, fcntl, subprocess
c = ctypes.CDLL(None, use_errno=True); c.syscall.restype = ctypes.c_long; L = ctypes.c_long
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
S = ctypes.create_string_buffer
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
AT = -100; me = os.getpid()
def init(flags=2, give=0): return sc(262, flags, give)
def mark(f, flags, mask, path, d=AT): return sc(263, f, flags, mask, d, path)
os.chdir(tempfile.mkdtemp())
def fid(p): b = S(struct.pack('Ii', 128, 0), 136); return b.raw[:8+struct.unpack('I', b.raw[:4])[0]] if sc(264, AT, p, b, S(4), 0x200) == 0 else None
seen = {}
def learn():
    for x in sorted({x for d, k, f in os.walk('.') for x in [d] + [d + '/' + y for y in f]}, reverse=True): seen[fid(x.encode())] = x
def events(f):
    o = []; learn()
    try: b = os.read(f, 65536)
    except BlockingIOError: return o
    while b:
        n, v, r, m, mask, fd, pid = struct.unpack('IBBHQii', b[:24]); x = [hex(mask), {me: 'me', 0: 0}.get(pid, 'kid'), fd if fd < 0 else 'fd']; i = b[24:n]
        if fd >= 0: os.close(fd)
        while i:
            k, _, l = struct.unpack('BBH', i[:4])
            if k == 4:
                p = struct.unpack('i', i[4:8])[0]
                if p >= 0: x.append(('pidfd', open(f'/proc/self/fdinfo/{p}').read().split('Pid:')[1].split()[0] == str(pid), fcntl.fcntl(p, 1))); os.close(p)
                else: x.append(('pidfd', p))
            elif k == 7: x.append(('mount', l, struct.unpack('Q', i[8:16])[0] > 1 << 31))
            else: hb, ht = struct.unpack('Ii', i[12:20]); x.append((k, i[20+hb:l].rstrip(b'\0'), seen.get(i[12:20+hb], 'gone')))
            i = i[l:]
        o.append(tuple(x)); b = b[n:]
    return o
T('what goes together', lambda: [(hex(x), init(x) if isinstance(init(x), str) else 'ok') for x in (0x80, 0x180, 0x282, 0xe80, 0x1000, 0x1e00, 0x1600, 0x1e80, 0x2002, 0x2202, 0x4000, 0x4080, 0x4200, 0x4100, 0x4004)])
os.mkdir('d'); os.mkdir('d/s'); os.mkdir('e'); open('d/a', 'w').close()
def people():
    f = init(0x82); o = [mark(f, 1, 0x38, b'd/a')]; open('d/a').close(); o.append(events(f)); p = os.fork()
    if p == 0: open('d/a').close(); os._exit(0)
    os.waitpid(p, 0); o.append(events(f)); os.close(f); f = init(0x282); mark(f, 1, 0x20, b'd/a'); open('d/a').close(); o.append(events(f)); os.close(f); return o
T('process descriptors', people)
def target(flags):
    f = init(flags); o = [mark(f, 1, 0x40000fc0 | 4, b'd')]
    for w in (lambda: open('d/n', 'w').close(), lambda: os.mkdir('d/k'), lambda: os.link('d/a', 'd/l'), lambda: os.symlink('a', 'd/y'), lambda: os.rename('d/n', 'd/m'), lambda: os.rename('d/m', 'e/m'), lambda: os.rename('e/m', 'd/m')):
        w(); o.append(events(f))
    for w in (lambda: os.unlink('d/m'), lambda: os.unlink('d/l'), lambda: os.unlink('d/y'), lambda: os.rmdir('d/k')): learn(); w(); o.append(events(f))
    os.close(f); return o
for x in (0xe02, 0x1e02): T(f'target ids {x:x}', lambda: target(x))
def rename(flags, where):
    f = init(flags); o = [mark(f, 1, 0x50000000, p) for p in where]
    for a, b in (('d/a', 'd/b'), ('d/b', 'e/b'), ('e/b', 'd/a'), ('d/s', 'e/s'), ('e/s', 'd/s')): os.rename(a, b); o.append(events(f))
    os.close(f); return o
T('renames of one folder', lambda: rename(0xc02, [b'd'])); T('renames of the other', lambda: rename(0xe02, [b'e'])); T('renames of both', lambda: rename(0x1e02, [b'd', b'e']))
T('renames asked wrongly', lambda: [(lambda f: (mark(f, 1, 0x10000000, b'd'), mark(f, 0x11, 0x10000000, b'd'), mark(f, 0x401, 0x10000000, b'd'), os.close(f)))(init(x)) for x in (2, 0x202, 0x402, 0xc02)])
def proc():
    f = init(); g = init(0x202); h = init(6); o = [mark(f, 1, 0x20, b'/proc/self/status'), mark(g, 1, 0x20, b'/proc/version'), mark(h, 1, 0x10000, b'/proc/version')]
    for x in (f, g, h): os.close(x)
    return o
T('watching /proc', proc)
def content(): f = init(10); o = [mark(f, 1, 0x100000, b'/proc/version'), mark(f, 1, 0x40100000, b'd')]; os.close(f); f = init(6); o.append(mark(f, 1, 0x100000, b'd/a')); os.close(f); return o
T('before content', content)
def mounts():
    f = init(0x4002); o = [mark(f, 0x111, 0x3000000, b'/proc/self/ns/mnt'), mark(f, 0x111, 0x20, b'/proc/self/ns/mnt'), mark(f, 1, 0x1000000, b'd'), mark(f, 0x111, 0x1000000, b'd'), events(f)]
    r = lambda *a: subprocess.run(a, capture_output=True).returncode; o += [r('mount', '-t', 'tmpfs', 't', 'e'), events(f), r('mount', '--bind', 'e', 'd/s'), events(f), r('umount', 'd/s'), events(f), r('umount', 'e'), events(f), mark(f, 0x112, 0x3000000, b'/proc/self/ns/mnt'), r('mount', '-t', 'tmpfs', 't', 'e'), r('umount', 'e'), events(f)]; os.close(f); return o
T('mounts', mounts)
def links():
    n = sc(26, 0x800); sc(27, n, b'd', 0xfff); os.link('d/a', 'd/l2'); o = []; b = os.read(n, 4096)
    while b: wd, m, k, l = struct.unpack('iIII', b[:16]); o.append((hex(m), b[16:16+l].rstrip(b'\0'))); b = b[16+l:]
    return o
T('a new link is told', links)
