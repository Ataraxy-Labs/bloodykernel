# the book of ended programs, groups of addresses, sockets by number, drafts of file systems, what one may know of mounts, reading without waiting
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def m86(n):
    if n not in M86: raise SystemExit(f"NO NUMBER {n}")
    return M86[n]
import os,ctypes,struct,socket,errno,time,sys
L=ctypes.CDLL(None,use_errno=True); L.syscall.restype=ctypes.c_long
def c(nr,*a):
    ctypes.set_errno(0); r=L.syscall(m86(nr),*[ctypes.c_long(x) if isinstance(x,int) else x for x in a]); return r if r>=0 else errno.errorcode[ctypes.get_errno()]
def t(n,f):
    try: print(n,f(),flush=True)
    except OSError as e: print(n,errno.errorcode[e.errno],flush=True)
os.makedirs('/tmp/b',exist_ok=True); os.chdir('/tmp/b')
# --- a space of processes keeps its own book
def book():
    open('book','w').close(); open('ro','w').close(); os.mkdir('dir')
    print('acct',c(89,b'nothing'),c(89,b'dir'),c(89,b'/dev/null'),c(89,b'ro/x'),c(89,1),c(89,b'book'))
    for f in (lambda:os._exit(3),lambda:os.kill(os.getpid(),9),lambda:os.execv('/bin/true',['true'])):
        pid=os.fork()
        if pid==0: f()
        os.waitpid(pid,0)
    print('off',c(89,0)); d=open('book','rb').read(); print('bytes',len(d))
    for i in range(0,len(d),64):
        flag,ver,tty,code,uid,gid,pid,ppid,bt,et=struct.unpack('=BBHIIIIIIf',d[i:i+32]); print(flag&~2,ver,tty,code,uid,gid,pid,ppid,abs(bt-time.time())<20,0<=et<500,d[i+48:i+64].rstrip(b'\0')[:4])
pid=c(220,0x20000000|17,0,0,0,0)
if pid==0: book(); sys.stdout.flush(); os._exit(0)
os.waitpid(pid,0)
# --- groups of addresses, in a network with lo alone
c(97,0x40000000); s=socket.socket(); s.close()
import fcntl
q=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); r=struct.pack('16sH',b'lo',0x49); fcntl.ioctl(q,0x8914,r.ljust(40,b'\0'))
G='224.0.0.77'; ip=socket.inet_aton
def so(s,n,b,l=0): t(f'set {l} {n} {len(b)}',lambda:s.setsockopt(l,n,b))
def req(ix,a,fam=2): return struct.pack('IIH2x4s',ix,0,fam,ip(a)).ljust(136,b'\0')
u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.setsockopt(1,2,1); u.bind(('',5007)); u.settimeout(.3)
for a in (req(1,G),req(1,G),req(9,G),req(1,'10.0.0.1'),req(1,G,10),b'x'*8): so(u,42,a)
so(u,45,req(1,'224.0.0.78')); so(u,45,req(9,G)); so(u,35,ip(G)+ip('127.0.0.1')); so(u,35,ip('224.0.0.79')+ip('0.0.0.0')); so(u,36,ip('224.0.0.80')+ip('127.0.0.1')); so(u,35,b'abc')
v=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); v.setsockopt(1,2,1); v.bind(('127.0.0.1',5007)); v.settimeout(.2)
o=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
t('no way',lambda:o.sendto(b'x',(G,5007))); so(o,32,ip('10.1.1.1')); so(o,32,ip('127.0.0.1')); t('sent',lambda:o.sendto(b'hello',(G,5007)))
def got(s):
    try: d,a=s.recvfrom(99); return d,a[0]
    except TimeoutError: return 'nothing'
t('got',lambda:got(u)); t('other address',lambda:got(v)); t('interface',lambda:socket.inet_ntoa(o.getsockopt(0,32,4)))
so(u,45,req(1,G)); t('sent',lambda:o.sendto(b'again',(G,5007))); t('left',lambda:got(u))
k=socket.socket(); k.bind(('127.0.0.1',0)); so(k,42,req(1,G)); so(k,35,ip(G)+ip('127.0.0.1')); k.listen(1)
p=socket.create_connection(k.getsockname()); a,_=k.accept(); so(a,45,req(1,G)); so(k,45,req(1,G))
# --- a file opened only as a place is closed for sockets
f=os.open('/tmp/b',os.O_PATH); b=ctypes.create_string_buffer(256); sys.stdout.flush()
print('place',[c(n,f,b,16,0,b,b) for n in (200,201,202,203,204,205,206,207,208,209,210,211,212,242)])
f=os.open('/dev/null',0); print('long name',c(203,f:=os.open('/dev/null',0),b,500)); print('null',[c(n,f,b,16,0,b,b) for n in (200,201,202,203,204,205,206,207,208,209,210)])
# --- drafts
c(97,0x20000); c(40,b'none',b'/',0,0x44000,0)
d=c(430,b'tmpfs',0); n=os.open('/dev/null',0)
for x in ((0,b'rw',0,0),(0,b'rw',b'x',0),(1,b'sync',b'false',0),(1,b'sync',0,0),(2,b'sync',b'x',1),(2,b'sync',b'x',0),(3,b'sync',b'/tmp',0),(3,b'sync',b'/tmp',-5),(4,b'sync',b'',-100),(5,b'sync',0,n),(5,b'sync',0,99),(5,b'sync',b'x',n),(3,b'size',b'/tmp',-100),(0,b'nosuch',0,0),(9,0,0,0),(6,0,0,0),(6,0,0,0)): print('draft',x[0],x[1:],c(431,d,*x))
# --- mounts one may know of
os.makedirs('m/a/p',exist_ok=True); os.makedirs('m/b',exist_ok=True); c(40,b't',b'm',b'tmpfs',0,0); os.makedirs('m/a/p'); os.makedirs('m/b')
A=b'm/a'; B=b'm/b'
print([c(40,A,A,0,0x1000,0),c(40,0,A,0,0x100000,0),c(40,b'm/a/p',b'm/a/p',0,0x1000,0),c(40,0,b'm/a/p',0,0x100000,0),c(40,A,B,0,0x5000,0),c(40,0,b'm/b',0,0x80000,0),c(40,0,b'm/b/p',0,0x80000,0)])
def uid(p): s=ctypes.create_string_buffer(256); c(291,-100,p,0,0x4000,s); return struct.unpack_from('Q',s,144)[0]
def stat(i,m): s=ctypes.create_string_buffer(2048); r=c(457,struct.pack('IIQQ',24,0,i,m),s,2048,0); return r,s
r,s=stat(uid(b'm/a'),2); g=struct.unpack_from('Q',s,80)[0]
for p in (b'm/b',b'm/b/p',b'm/a'):
    r,s=stat(uid(p),6); print(p,r,struct.unpack_from('Q',s,88)[0]==g,struct.unpack_from('Q',s,96)[0]==g,struct.unpack_from('Q',s,96)[0]==0)
root=uid(b'/'); ids=(ctypes.c_uint64*64)()
print('list',c(458,struct.pack('IIQQ',24,0,root,0),ids,64,0)>2,c(458,struct.pack('IIQQ',24,0,root,5),ids,64,0),c(458,struct.pack('IIQQ',24,0,5,0),ids,64,0))
sys.stdout.flush(); pid=os.fork()
if pid==0:
    os.chroot('/tmp/b'); os.chdir('/'); print('root there',c(458,struct.pack('IIQQ',24,0,root,0),ids,64,0)>2); os.setgid(65534); os.setuid(65534)
    print('stranger',c(458,struct.pack('IIQQ',24,0,root,0),ids,64,0),stat(root,1)[0],c(458,struct.pack('IIQQ',24,0,2**64-1,0),ids,64,0)); sys.stdout.flush(); os._exit(0)
os.waitpid(pid,0)
f=os.open('/tmp/b/ro',os.O_RDONLY); g=os.open(f'/proc/self/fd/{f}',os.O_PATH|os.O_NOFOLLOW); print('onto a descriptor',c(40,b'/tmp/b/book',b'/proc/self/fd/%d'%g,0,0x1000,0))
# --- without waiting
for p in ('/tmp/b/ro','/bin/true'): t(p,lambda:os.preadv(os.open(p,0),[bytearray(1)],0,os.RWF_NOWAIT))
