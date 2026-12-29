# Keys that were asked for and not found, rings that take only some keys, moving, and where request_key puts things.
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def m86(n):
    if n not in M86: raise SystemExit(f"NO NUMBER {n}")
    return M86[n]
import ctypes, os, errno, struct
L = ctypes.CDLL(None, use_errno=True)
def e(r): return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n, *a): return e(L.syscall(ctypes.c_long(m86(n)), *[ctypes.c_long(x) if isinstance(x, int) else x for x in a]))
def ctl(*a): return sc(219, *a, *([0] * (5 - len(a))))
def add(t, d, v, ring): return sc(217, t, d, v, len(v) if v else 0, ring)
def req(t, d, info, ring): return sc(218, t, d, info, ring)
def rd(k):
    b = ctypes.create_string_buffer(64); r = ctl(11, k, b, 64); return r if isinstance(r, str) else b.raw[:min(r, 64)]
def ring(k): r = rd(k); return r if isinstance(r, str) else [x for x in struct.unpack(f'{len(r) // 4}i', r)]
def n(k): r = ring(k); return r if isinstance(r, str) else len(r)
def what(k):
    b = ctypes.create_string_buffer(200); r = ctl(6, k, b, 200); return r if isinstance(r, str) else b.value.decode()
def go(name, f):
    r, w = os.pipe()
    if os.fork() == 0:
        ctl(1, None)
        try: s = repr(f())
        except Exception as x: s = 'broke ' + repr(x)
        os.write(w, s.encode()); os._exit(0)
    os.close(w); s = b''
    while (k := os.read(r, 65536)): s += k
    os.close(r); os.wait(); print(name, s.decode(), flush=True)
P, S, T, U = -2, -3, -1, -4
def negative():
    o = [req(b'user', b'nobody has it', None, P), n(P), req(b'user', b'nobody has it', b'please', P), n(P)]
    k = ring(P)[0]; o += [what(k), rd(k), ctl(17, k, None, 0), req(b'user', b'nobody has it', None, 0), req(b'user', b'nobody has it', b'please', P), n(P), ctl(8, k, S), n(S), ctl(5, k, 0x3f3f0000), ctl(10, P, b'user', b'nobody has it', 0)]
    z = add(b'user', b'nobody has it', b'here', P); o += [z == k, rd(z), n(P), ctl(3, k), rd(k)]; return o
go('not found', negative)
def place(d, thread=False, proc=False):
    def f():
        if thread: ctl(0, T, 1)
        if proc: ctl(0, P, 1)
        o = [ctl(14, d), ctl(14, -1), req(b'user', b'x', b'y', 0)]; return o + [n(k) for k in (T, P, S)]
    return f
for d in range(-1, 9):
    if d in (4, 5): continue
    go(f'place {d}', lambda: [place(d)()])
go('place 0, thread', place(0, True, True)); go('place 0, process', place(0, False, True)); go('place 3, process', place(3, False, True))
def closedses(): return [ctl(5, S, 0x0b000000), ctl(14, 3), req(b'user', b'desc', b'y', 0), n(S), ctl(5, S, 0x3f000000)]
go('session it may not write', closedses)
def kids(): ctl(14, 2); r, w = os.pipe(); (os.fork() or (os.write(w, repr((ctl(14, 3), ctl(14, -1))).encode()), os._exit(0))); os.wait(); return os.read(r, 99), ctl(14, -1)
go('default of a child', kids)
def move():
    a, b = add(b'keyring', b'a', None, P), add(b'keyring', b'b', None, P); k, z = add(b'user', b'k', b'1', a), add(b'user', b'k', b'2', b); o = []
    for x in ((k, a, k, 0), (k, k, a, 0), (k, b, a, 0), (k, a, b, 2), (k, a, a, 0), (0x7ffffffe, a, b, 2), (k, a, b, 1), (k, a, b, 0), (a, P, b, 0), (b, P, a, 0)): o.append((ctl(30, *x), n(a), n(b)))
    return o + [ctl(8, k, z), ctl(8, k, k), ctl(9, k, z)]
go('move', move)
def rules():
    o = []; u = add(b'user', b'u', b'1', P); i = 0
    for t, r in ((None, b'x'), (b'asymmetric', None), (b'nosuch', b'x'), (b'user', b'x'), (b'keyring', b'x'), (b'logon', b'x'), (b'.a', b'x'), (b'', b'x'), (b'asymmetric', b'bogus'), (b'asymmetric', b'builtin_trusted'), (b'asymmetric', b'builtin_and_secondary_trusted'),
            (b'asymmetric', b'key_or_keyring'), (b'asymmetric', b'key_or_keyring:'), (b'asymmetric', b'key_or_keyring:x'), (b'asymmetric', b'key_or_keyring:-3'), (b'asymmetric', b'key_or_keyring:0'), (b'asymmetric', b'key_or_keyring:2147483646'), (b'asymmetric', b'key_or_keyring:%d' % u), (b'asymmetric', b'key_or_keyring:%d:chain' % u), (b'asymmetric', b'key_or_keyring:%d:chai' % u), (None, None)):
        i += 1; k = add(b'keyring', b'r%d' % i, None, P); had = add(b'user', b'old', b'1', k)
        o.append((ctl(29, k, t, r), add(b'user', b'new', b'1', k), add(b'user', b'old', b'2', k), ctl(8, u, k), ctl(29, k, None, None), ctl(9, had, k))); o[-1] = tuple('a key' if isinstance(x, int) and x > 0 else x for x in o[-1])
    a = add(b'keyring', b'self', None, P); b = add(b'keyring', b'other', None, P); o += [ctl(29, u, None, None), ctl(29, a, b'asymmetric', b'key_or_keyring:%d' % a), ctl(29, b, b'asymmetric', b'key_or_keyring:%d' % a), ctl(29, a, b'asymmetric', b'key_or_keyring:%d:chain' % b)]
    return o
go('rules', rules)
def unseen(): k = add(b'user', b'k', b'1', P); return ctl(5, k, 0x3e3e0000), what(k), ctl(17, k, None, 0), ctl(17, 0x7ffffffe, None, 0), what(0x7ffffffe)
go('may not be looked at', unseen)
def many(uid):
    def f():
        os.setresuid(uid, uid, uid); r = ctl(1, None); i = 0
        while i < 2300 and isinstance(k := add(b'user', b'%d' % i, b'1', S), int): i += 1
        ctl(7, S); return k if isinstance(k, str) else 0, 1900 < i < 2001 or i, i == 2300
    return f
go('too many', many(4321)); go('too many for root', many(0))
def big():
    os.setresuid(4322, 4322, 4322); ctl(1, None); i = 0
    while i < 90 and isinstance(k := add(b'user', b'%d' % i, b'x' * 32000, S), int): i += 1
    ctl(7, S); return k if isinstance(k, str) else 0, i
go('too much', big)
print(sorted((x, open('/proc/sys/kernel/keys/' + x).read().strip()) for x in os.listdir('/proc/sys/kernel/keys')))
