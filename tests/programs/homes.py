# message queues as files, who a file's signals go to in another process space, hung up terminals, what two processes share, holes, process 1
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def m86(n):
    if n not in M86: raise SystemExit(f"NO NUMBER {n}")
    return M86[n]
import os,ctypes,fcntl,signal,struct,time,termios,errno
L=ctypes.CDLL(None,use_errno=True); L.syscall.restype=ctypes.c_long
def c(nr,*a):
    ctypes.set_errno(0); r=L.syscall(m86(nr),*[ctypes.c_long(x) if isinstance(x,int) else x for x in a]); return r if r>=0 else -ctypes.get_errno()
def t(n,f):
    try: print(n,f(),flush=True)
    except OSError as e: print(n,errno.errorcode[e.errno],flush=True)
os.makedirs('/tmp/h',exist_ok=True); os.chdir('/tmp/h')
# --- queues
c(97,0x08000000)
print('mount',c(40,b'mqueue',b'/tmp/h',b'mqueue',0,0)); os.chdir('/tmp/h')
q=c(180,b'one',os.O_CREAT|os.O_RDWR|os.O_NONBLOCK,0o640,0); print('open',q>=0)
t('list',lambda:os.listdir('.')); t('mode',lambda:oct(os.stat('one').st_mode)); t('size',lambda:os.stat('one').st_size)
print('send',c(182,q,b'hello',5,3,0))
t('text',lambda:open('one').read().split())
t('make',lambda:os.close(os.open('two',os.O_CREAT|os.O_RDWR,0o600))); t('list',lambda:sorted(os.listdir('.')))
t('dir',lambda:os.mkdir('d')); t('link',lambda:os.symlink('a','b'))
p=c(180,b'two',os.O_RDWR|os.O_NONBLOCK,0,0); print('by name',p>=0,c(183,p,ctypes.create_string_buffer(8192),8192,0,0))
t('gone',lambda:os.unlink('one')); print('again',c(180,b'one',os.O_RDWR,0,0),c(182,q,b'x',1,0,0)); print('unlink',c(181,b'two'),c(181,b'two')); t('list',lambda:os.listdir('.'))
pid=os.fork()
if pid==0: c(97,0x08000000); print('other space',c(180,b'three',os.O_RDWR,0,0),os.listdir('/tmp/h'),flush=True); os._exit(0)
os.waitpid(pid,0); os.chdir('/'); print('umount',c(39,b'/tmp/h',2))
# --- signals of a file, in a space of processes
def space(f):
    pid=c(220,0x20000000|17,0,0,0,0)
    if pid==0: f(); os._exit(0)
    os.waitpid(pid,0)
def one():
    r,w=os.pipe(); signal.pthread_sigmask(signal.SIG_BLOCK,[signal.SIGUSR1])
    print('own',fcntl.fcntl(r,8,L.getpid()),fcntl.fcntl(r,9)); t('nobody',lambda:fcntl.fcntl(r,8,77))
    fcntl.fcntl(r,10,int(signal.SIGUSR1)); fcntl.fcntl(r,4,0x2000); os.write(w,b'x')
    x=signal.sigtimedwait([signal.SIGUSR1],5); print('signal',x and (x.si_signo,x.si_code),flush=True)
space(one)
# --- a terminal that is hung up
m,s=os.openpty(); print('disc',c(29,s,0x5423,struct.pack('i',0)),c(29,s,0x5423,struct.pack('i',29)))
b=ctypes.create_string_buffer(18); print('old form',c(29,s,0x5405,b),b.raw[:8].hex(),c(29,s,0x5406,b),c(29,s,0x5405,0))
print('hang',c(29,s,0x5437,0)); t('read',lambda:os.read(s,5)); t('write',lambda:os.write(s,b'x')); print('ask',c(29,s,0x5401,b2:=ctypes.create_string_buffer(64)))
os.close(s); os.close(m)
# --- what two have in common
def kc(flags):
    r,w=os.pipe(); pid=c(220,flags|17,0,0,0,0)
    if pid==0: os.close(w) if not flags&0x400 else 0; os.read(r,1); os._exit(0)
    print(hex(flags),[int(c(272,os.getpid(),pid,k,0,0)!=0) for k in range(7)]); os.write(w,b'x'); os.waitpid(pid,0)
for f in (0,0x400,0x200,0x80000000,0x40000): kc(f)
print('no such',c(272,os.getpid(),os.getpid(),8,0,0),c(272,0,os.getpid(),0,0,0),c(272,os.getpid(),os.getpid(),0,999,0))
# --- holes, in a file system in memory
c(40,b't',b'/tmp/h',b'tmpfs',0,b'size=1m'); f=os.open('/tmp/h/f',os.O_RDWR|os.O_CREAT); os.pwrite(f,b'a',8192); os.pwrite(f,b'b',40000)
for a in (0,8191,8192,9000,12288,40000,40960,99999):
    for h in (3,4): t(f'seek {a} {h}',lambda:os.lseek(f,a,h))
for mode in (0,3,0x10,8,0x20): print('allocate',mode,c(47,f,mode,8192,4096),os.fstat(f).st_blocks,c(62,f,0,3))
os.close(f); c(39,b'/tmp/h',2)
# --- process 1, and small answers
print('1:',c(120,1),c(141,0,1),c(100,1,ctypes.create_string_buffer(8),ctypes.create_string_buffer(8)),c(123,1,128,ctypes.create_string_buffer(128))>0)
print(c(158,-1,0),c(88,-100,0,0,0),c(29,os.open('/dev/null',0),0x5405,b))
def small():
    os.setgid(65534); os.setuid(65534); print('stranger',c(100,1,ctypes.create_string_buffer(8),ctypes.create_string_buffer(8)),c(129,1,0),flush=True); os._exit(0)
pid=os.fork()
if pid==0: small()
os.waitpid(pid,0)
# --- who listens to a mount or a file system hears only of those
os.makedirs('/tmp/h/a',exist_ok=True); os.makedirs('/tmp/h/b',exist_ok=True); c(40,b't',b'/tmp/h/a',b'tmpfs',0,0); c(40,b'/tmp/h/a',b'/tmp/h/b',b'',0x1000,0)
def heard(f):
    try: d=os.read(f,4096)
    except OSError as e: return errno.errorcode[e.errno]
    o=[]
    while d: n,v,_,m,mask,fd,pid=struct.unpack('IBBHQii',d[:24]); o.append((hex(mask),fd>=0,pid==os.getpid())); fd>=0 and os.close(fd); d=d[n:]
    return o
for kind in (0,0x10,0x100):
    f=c(262,2,os.O_RDONLY); print('mark',hex(kind),c(263,f,1|kind,0x23,-100,b'/tmp/h/a'))
    for d in ('a','b'):
        with open(f'/tmp/h/{d}/x','w') as x: x.write('1')
        open(f'/tmp/h/{d}/x').read(); print(d,heard(f))
    print('ignore',c(263,f,1|0x20|kind,1,-100,b'/tmp/h/a')); open('/tmp/h/a/x').read(); print(heard(f)); open('/tmp/h/a/x','w').write('1'); open('/tmp/h/a/x').read(); print(heard(f)); os.close(f)
f=c(262,2|0x200,os.O_RDONLY); print('folder events of a file',c(263,f,1,0x100,-100,b'/tmp/h/a/x'),c(263,f,1,0x10000000,-100,b'/tmp/h/a')); os.close(f)
c(39,b'/tmp/h/b',2); c(39,b'/tmp/h/a',2)
