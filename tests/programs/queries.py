# clone3's checks, PROCMAP_QUERY, /dev/random's calls, handles of files, IPV6_ADDRFORM, settings of a network
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def m86(n):
    if n not in M86: raise SystemExit(f"NO NUMBER {n}")
    return M86[n]
import ctypes,errno,os,struct,socket,fcntl,mmap,signal
L=ctypes.CDLL(None,use_errno=True); L.syscall.restype=ctypes.c_long; L.mmap.restype=ctypes.c_long; L.mmap.argtypes=[ctypes.c_long]*6
def c(nr,*a):
    ctypes.set_errno(0); r=L.syscall(m86(nr),*[ctypes.c_long(x) if isinstance(x,int) else x for x in a]); return r if r>=0 else errno.errorcode[ctypes.get_errno()]
A=ctypes.addressof
base=L.mmap(0,8192,3,0x22,-1,0); L.mprotect(ctypes.c_long(base+4096),ctypes.c_long(4096),0); bad=base+4096
def put(b,at=None): at=at or base; ctypes.memmove(at,b,len(b)); return at
def clone(flags,size,pidfd=0,tail=b'',edge=False,sig=17):
    b=struct.pack('<11Q',flags,pidfd,0,0,sig,0,0,0,0,0,0)+tail; at=bad-len(b) if edge else base; put(b,at)
    r=c(435,at,size)
    if r==0: os._exit(0)
    if isinstance(r,int): os.waitpid(r,0); return 'made'
    return r
print('clone3',clone(0,88),clone(0,88,edge=True),clone(0,89,edge=True),clone(0,89,tail=b'\0'),clone(0,89,tail=b'\1'),clone(0,97,tail=b'\0'*9),clone(0,97,tail=b'\0'*8+b'\1'),clone(0,63),clone(0,64),clone(0x1000,88,pidfd=bad),clone(0x1000,88,pidfd=base+200))
# map queries
def q(f,addr,flags=0,size=104,name=0,ids=0,tail=b''):
    b=struct.pack('<QQQ5Q Q II II QQ',size,flags,addr,0,0,0,0,0,0,0,0,name,ids,base+1024 if name else 0,base+3000 if ids else 0)+tail; put(b)
    r=c(29,f.fileno(),0xc0686611,base)
    if r!=0: return r
    return struct.unpack('<QQQ5Q Q II II QQ',ctypes.string_at(base,104))
f=open('/proc/self/maps'); lines=[l.split(None,5) for l in open('/proc/self/maps')]
ok=0
for l in lines:
    a,b=[int(x,16) for x in l[0].split('-')]; r=q(f,a,name=1000)
    if isinstance(r,str): print(l,r); continue
    n=ctypes.string_at(base+1024).decode() if r[11] else ''
    fl=sum(1<<i for i,x in enumerate('rwx') if l[1][i]==x)|(8 if l[1][3]=='s' else 0)
    if (r[3],r[4],r[5],r[6],r[7],r[8])==(a,b,fl,4096,int(l[2],16),int(l[4])) and n==(l[5].strip() if len(l)>5 else ''): ok+=1
    else: print('other',l,r,n)
print('ranges as in maps',ok==len(lines))
first=int(lines[0][0].split('-')[0],16)
print(q(f,first-1),q(f,first-1,16)[3]==first,q(f,first,2) if lines[0][1][1]!='w' else 'ENOENT',q(f,first,64),q(f,(1<<64)-1),q(f,first,size=20),q(f,first,size=5000),q(f,first,size=105,tail=b'\1'),q(f,first,name=3),q(f,first,32)!='ENOENT')
r=q(f,first,ids=20); print('id',r[12] in (0,20)); put(struct.pack('<QQQ',24,0,first)); print(c(29,f.fileno(),0xc0686611,base),c(29,f.fileno(),0xc0686611,bad),c(29,f.fileno(),0x1234,base),c(29,open('/proc/self/status').fileno(),0xc0686611,base))
# random
r=os.open('/dev/urandom',os.O_RDWR); b=ctypes.create_string_buffer(64)
print('random',c(29,r,0x80045200,b),struct.unpack('i',b[:4])[0],c(29,r,0x80045200,bad),c(29,r,0x5204,0),c(29,r,0x5206,0),c(29,r,0x5401,b),c(29,r,0x80085202,b))
ctypes.memmove(b,struct.pack('i',-1),4); print(c(29,r,0x40045201,b)); ctypes.memmove(b,struct.pack('ii',8,4)+b'abcd',12); print(c(29,r,0x40085203,b),c(29,r,0x40045201,b),c(29,r,0x5207,0))
# handles
open('/tmp/hh','w'); h=ctypes.create_string_buffer(200); mid=ctypes.c_long()
def nh(fl,path=b'/tmp/hh',room=128): ctypes.memmove(h,struct.pack('I',room),4); return c(264,-100,path,h,ctypes.byref(mid),fl)
print('handle',nh(0),nh(0x200),nh(0x202),nh(2),nh(4),nh(1),nh(0x400),nh(0x200,b'/proc/filesystems'),nh(0,b'/proc/filesystems'),nh(0x800))
# IPv4 from IPv6
s=socket.socket(10,1); s.bind(('::',0)); s.listen(); port=s.getsockname()[1]; k=socket.create_connection(('127.0.0.1',port)); a,_=s.accept()
def form(x,v=2):
    try: x.setsockopt(41,1,v); return 'ok'
    except OSError as e: return errno.errorcode[e.errno]
n=socket.socket(10,1); k6=socket.create_connection(('::1',port)); a6,_=s.accept()
print('form',form(a,10),form(a),form(a),form(n),form(s),form(a6),form(k),a.getsockopt(1,39))
a.send(b'x'); print(k.recv(1), socket.socket(fileno=os.dup(a.fileno())).getsockname()[0], k.getpeername()[0]); 
# option levels, and what a socket keeps after connect with no family
def t(f):
    try: r=f(); return 'ok' if r is None else r
    except OSError as e: return errno.errorcode[e.errno]
for fam in (2,10):
    for ty in (1,2):
        x=socket.socket(fam,ty); print(fam,ty,[(l,t(lambda:x.setsockopt(l,99,2)),t(lambda:x.getsockopt(l,99))) for l in (6,17,41,255,999)])
for ty in (1,2):
    s=socket.socket(2,ty); s.bind(('127.0.0.1',0)); P=s.getsockname()
    if ty==1: s.listen()
    for how in ((),('',0),('127.0.0.1',0),('',45671),('127.0.0.1',45671)):
        k=socket.socket(2,ty); k.setsockopt(1,2,1)
        if how: k.bind(how)
        k.connect(P); m=k.getsockname(); ctypes.memset(base,0,16); r=c(203,k.fileno(),base,16); g=k.getsockname(); print(ty,how,r,g[0],g[1]==m[1],g[1]==0,t(k.getpeername),t(lambda:k.bind(('127.0.0.1',45672)))); k.close()
# settings of a network, only in networks of our own
T='/proc/sys/net/ipv4/conf/%s/tag'; rd=lambda x: open(x).read().strip(); 
def wr(x,v): open(x,'w').write(v)
L.unshare(0x40000000); wr(T%'lo','5'); wr('/proc/sys/net/ipv4/ip_forward','1'); wr('/proc/sys/net/core/somaxconn','77')
r,w=os.pipe()
if os.fork()==0:
    L.unshare(0x40000000); os.write(w,repr([rd(T%'lo'),rd(T%'default'),rd('/proc/sys/net/core/somaxconn')]).encode()); wr(T%'lo','9'); os.write(w,rd(T%'lo').encode()); os._exit(0)
os.wait(); print('settings',os.read(r,200),rd(T%'lo'),rd('/proc/sys/net/core/somaxconn'),rd('/proc/sys/net/ipv4/ip_forward'))
P='/proc/sys/net/ipv4/ip_unprivileged_port_start'; print('ports',rd(P)); wr(P,'80')
if os.fork()==0: os.setuid(1000); print(rd(P),[t(lambda:socket.socket(2,1).bind(('0.0.0.0',p))) for p in (79,80,443)],flush=True); os._exit(0)
os.wait()
