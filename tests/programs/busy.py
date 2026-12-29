# "text file busy": which open files keep a program from being started, and which running programs keep a file from being written.
import os, errno, fcntl, shutil, ctypes, mmap, time
c = ctypes.CDLL(None, use_errno=True)
def go(p):
    pid = os.fork()
    if pid == 0:
        try: os.execve(p, ['true'], {})
        except OSError as e: os._exit(100 + e.errno)
    s = os.waitpid(pid, 0)[1]; return os.waitstatus_to_exitcode(s) if s < 100 << 8 else errno.errorcode[(s >> 8) - 100]
def tryopen(p, how):
    try: f = os.open(p, how); os.close(f); return 'open'
    except OSError as e: return errno.errorcode[e.errno]
exe = open('/bin/true', 'rb').read() if os.path.getsize('/bin/true') < 200000 else open(shutil.which('sleep'), 'rb').read()
slow = open(shutil.which('sleep'), 'rb').read()
def mem(data, seals=0, flags=0):
    f = os.memfd_create('x', os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING | flags); os.write(f, data)
    if seals: fcntl.fcntl(f, 1033, seals)
    return f
P = '/proc/self/fd/%d'
f = mem(exe); print('memfd still open', go(P % f), go(P % f))
f = mem(exe, 15); print('sealed', go(P % f))
f = mem(exe); d = os.dup(f); print('copied handle', go(P % f), go(P % d))
f = mem(exe); g = os.open(P % f, os.O_RDONLY); print('opened again to read', go(P % g), go(P % f))
f = mem(exe); g = os.open(P % f, os.O_RDWR); print('opened again to write', go(P % f), go(P % g)); os.close(g); print('and closed', go(P % f))
f = mem(exe); g = os.open(P % f, os.O_WRONLY); os.close(f); print('only the second left', go(P % g))
f = mem(exe); m = mmap.mmap(f, 4096, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE); print('mapped to write', go(P % f))
f = mem(slow); r, w = os.pipe(); p = os.fork()
if p == 0: os.set_inheritable(w, True); os.close(r); os.execve(P % f, ['sleep', '9'], {})
os.close(w)
time.sleep(.3)
print('while it runs', tryopen(P % f, os.O_RDWR), tryopen(P % f, os.O_RDONLY), os.pwrite(f, b'\0', len(slow) + 5), end=' ')
try: os.ftruncate(f, len(slow) + 9); print('cut')
except OSError as e: print(errno.errorcode[e.errno])
os.kill(p, 9); os.waitpid(p, 0); print('after it', tryopen(P % f, os.O_RDWR))
for how, name in ((os.O_RDWR, 'both'), (os.O_WRONLY, 'write'), (os.O_RDONLY, 'read'), (os.O_PATH, 'path')):
    open('/tmp/x', 'wb').write(exe); os.chmod('/tmp/x', 0o755); f = os.open('/tmp/x', how); a = go('/tmp/x'); os.close(f); print('a file open to', name, a, go('/tmp/x'))
f = os.open('/tmp', os.O_TMPFILE | os.O_RDWR, 0o755); os.write(f, exe); g = os.open(P % f, os.O_RDONLY); a = go(P % f); os.close(f); print('without a name', a, go(P % g))
f = os.open('/tmp/x', os.O_RDWR); m = mmap.mmap(f, 4096, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE); os.close(f); print('mapped only', go('/tmp/x')); m.close(); print('unmapped', go('/tmp/x'))
f = os.memfd_create('y', 0); os.write(f, b'#!/bin/true\n'); print('a script', go(P % f))
# an overlay that was made and has no mount yet, while others come and go: runc keeps its own program safe in one
L = ctypes.c_long
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a):
    ctypes.set_errno(0); r = c.syscall(L(M86[n] if n in M86 else miss(n)), *[L(x) if isinstance(x, int) else x for x in a]); return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
for d in 'abcm': os.mkdir('/tmp/' + d)
for d in 'abc': open('/tmp/%s/in-%s' % (d, d), 'w').write(d)
def make(a, b):
    f = sc(430, b'overlay', 1); return f, sc(431, f, 1, b'lowerdir', b'/tmp/%s:/tmp/%s' % (a, b), 0), sc(431, f, 6, 0, 0, 0)
def look(m):
    try: d = os.open('in-a', os.O_RDONLY, dir_fd=m); return os.read(d, 9), sorted(os.listdir(P % m))
    except OSError as e: return errno.errorcode[e.errno]
one = make(b'a', b'b'); two = make(b'a', b'c'); print('two overlays', one[1:], two[1:])
print('a third by mount', sc(40, b'x', b'/tmp/m', b'overlay', 0, b'lowerdir=/tmp/b:/tmp/c'), sorted(os.listdir('/tmp/m')), sc(39, b'/tmp/m', 0))
for i in range(300): sc(40, b'x', b'/tmp/m', b'tmpfs', 0, b''); [open('/tmp/m/%d' % k, 'w').close() for k in range(20)]; sc(39, b'/tmp/m', 0)
m = sc(432, one[0], 1, 1); print('the first', look(m)); n = sc(432, two[0], 1, 1); print('the second', look(n))
os.close(one[0]); os.close(two[0]); three = make(b'b', b'a'); print('without their makers', look(m), look(n)); os.close(m); print('left', look(n), look(sc(432, three[0], 1, 1)))
