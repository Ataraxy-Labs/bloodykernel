# access lists of files: what is refused, the mode beside them, who may do what, what a folder hands on, and no NUMA calls
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def m86(n):
    if n not in M86: raise SystemExit(f"NO NUMBER {n}")
    return M86[n]
import os,struct,errno,stat,ctypes,shutil
A,D='system.posix_acl_access','system.posix_acl_default'
def acl(*l): return struct.pack('<I',2)+b''.join(struct.pack('<HHI',t,p,i) for t,p,i in l)
N=0xffffffff
def t(f):
    try: r=f(); return 'ok' if r is None else r
    except OSError as e: return errno.errorcode[e.errno]
def show(p,k=A):
    r=t(lambda:os.getxattr(p,k)); return r if isinstance(r,str) else [tuple(x if x!=N else -1 for x in struct.unpack_from('<HHI',r,4+i)) for i in range(0,len(r)-4,8)]
mode=lambda p: oct(os.lstat(p).st_mode&0o7777)
full=acl((1,7,N),(2,6,1000),(2,0,1001),(4,5,N),(8,3,2000),(16,6,N),(32,4,N))
def as_(uid,gid,f,groups=()):
    r,w=os.pipe(); k=os.fork()
    if k==0:
        os.setgroups(groups); os.setgid(gid); os.setuid(uid); os.write(w,str(f()).encode()); os._exit(0)
    os.waitpid(k,0); os.close(w); x=os.read(r,300).decode(); os.close(r); return x
for base in ('/tmp','/var/tmp'):
    d=base+'/lists'; shutil.rmtree(d,ignore_errors=True); os.mkdir(d); os.chmod(d,0o777); os.chdir(d); os.umask(0o022)
    open('f','w').write('text'); os.symlink('f','l'); os.mkdir('d'); s=lambda p,k,v,fl=0: t(lambda:os.setxattr(p,k,v,fl))
    print(show('f'),show('d',D),s('f',A,b''),s('f',A,b'\2\0'),s('f',A,b'\1\0\0\0'),s('f',A,b'\2\0\0\0'),s('f',A,b'\2\0\0\0\1'),s('f',D,full),s('f',D,b''))
    print([s('f',A,acl(*x)) for x in (((1,7,N),),((1,7,N),(4,5,N),(32,9,N)),((4,7,N),(1,5,N),(32,1,N)),((1,7,N),(2,5,5),(4,5,N),(32,1,N)),((1,7,N),(4,5,N),(8,5,7),(16,1,N)),((1,7,N),(4,5,N),(3,1,N),(32,0,N)),((1,7,N),(2,5,N),(4,1,N),(16,1,N),(32,0,N)))])
    print(s('f',A,acl((1,6,N),(4,4,N),(32,0,N))),show('f'),mode('f'),os.listxattr('f'))
    print(s('f',A,acl((1,6,N),(4,6,N),(16,4,N),(32,0,N))),show('f'),mode('f'),os.listxattr('f'))
    print(s('f',A,full,1),s('f',A,full,2),show('f'),mode('f'),t(lambda:os.getxattr('f',A,follow_symlinks=False))==full)
    may=lambda p='f': (os.access(p,4),os.access(p,2),os.access(p,1),t(lambda:os.close(os.open(p,os.O_RDWR))))
    for u,g,gs in ((1000,9,()),(1001,9,()),(1002,0,()),(1002,2000,()),(1002,9,(2000,)),(1002,9,(0,2000)),(1003,9,()),(1001,2000,())): print(u,g,gs,as_(u,g,may,gs))
    os.chmod('f',0o640); print(show('f'),as_(1000,9,may)); os.chmod('f',0o604); print(show('f'),as_(1000,9,may),as_(1003,9,may))
    print('strange',as_(1000,9,lambda:(s('f',A,full),t(lambda:os.removexattr('f',A)),show('f')[0])),t(lambda:os.setxattr('l',A,full,follow_symlinks=False)),t(lambda:os.getxattr('l',A,follow_symlinks=False)))
    print('remove',t(lambda:os.removexattr('f',A)),t(lambda:os.removexattr('f',A)),t(lambda:os.removexattr('f',D)),mode('f'),show('f'))
    os.chown('d',1000,1000); print(s('d',D,acl((1,7,N),(2,7,1005),(4,5,N),(16,7,N),(32,1,N))),mode('d'),show('d'),show('d',D),os.listxattr('d'))
    os.umask(0o077); os.mkdir('d/s'); open('d/n','w'); os.mknod('d/p',0o666|stat.S_IFIFO); os.symlink('x','d/k'); os.close(os.open('d/m',os.O_CREAT|os.O_WRONLY,0o600)); x=os.open('d',os.O_TMPFILE|os.O_RDWR,0o666)
    for p in ('d/s','d/n','d/p','d/m'): print(p,mode(p),show(p),show(p,D)=='ENODATA')
    print('nameless',oct(os.fstat(x).st_mode),len(os.listxattr(x))); os.close(x)
    print(s('d',D,acl((1,7,N),(4,5,N),(32,0,N)))); open('d/q','w'); os.mkdir('d/r'); print(mode('d/q'),show('d/q'),mode('d/r'),show('d/r'),show('d/r',D)); print(t(lambda:os.removexattr('d',D)),show('d',D)); open('d/z','w'); print(mode('d/z')); shutil.copy2('f','g'); os.chdir('/'); shutil.rmtree(d)
L=ctypes.CDLL(None,use_errno=True)
for n in range(235,240): ctypes.set_errno(0); print(n,L.syscall(m86(n),0,0,0,0,0,0),errno.errorcode[ctypes.get_errno()],end=' ')
print()
