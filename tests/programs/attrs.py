# setxattrat, getxattrat, listxattrat and removexattrat, the calls of Linux 6.13 for small things kept with a file
import os, ctypes, errno, struct
L=ctypes.CDLL(None,use_errno=True); L.syscall.restype=ctypes.c_long
def c(nr,*a):
    r=L.syscall(ctypes.c_long(nr),*[ctypes.c_long(x) if isinstance(x,int) else x for x in a]); return r if r>=0 else errno.errorcode[ctypes.get_errno()]
KEEP=[]
def args(v,n,fl=0,extra=b''): 
    b=ctypes.create_string_buffer(v,max(n,1)) if isinstance(v,bytes) else v; KEEP.append(b); x=struct.pack('QII',ctypes.addressof(b) if b is not None else 0,n,fl)+extra; return ctypes.create_string_buffer(x,len(x)),len(x),b
E,N=0x1000,0x100
def st(d,p,f,n,v,fl=0,**k): a,z,b=args(v,len(v),fl,**k); return c(463,d,p,f,n,a,z)
def gt(d,p,f,n,room=100,fl=0,**k): a,z,b=args(b'\0'*room,room,fl,**k); r=c(464,d,p,f,n,a,z); return r if isinstance(r,str) else (r,b.raw[:r] if room else b'')
def ls(d,p,f,room=500): b=ctypes.create_string_buffer(max(room,1)); r=c(465,d,p,f,b if room else None,room); return r if isinstance(r,str) or not room else sorted(b.raw[:r].split(b'\0')[:-1])
def rm(d,p,f,n): return c(466,d,p,f,n)
os.makedirs('/tmp/w'); os.system('mount -t tmpfs t /tmp/w'); os.chdir('/tmp/w')
open('f','w').write('x'); os.symlink('f','l'); os.mkdir('d'); D=os.open('.',os.O_RDONLY); F=os.open('f',os.O_RDONLY); P=os.open('f',os.O_PATH); W=-100
print('set',st(D,b'f',0,b'user.a',b'one'),st(W,b'l',0,b'user.b',b'two'),st(F,b'',E,b'user.c',b'three'),st(F,None,E,b'user.d',b''),st(P,b'',E,b'user.e',b'5'),st(D,b'l',N,b'user.z',b'1'),st(D,b'l',N,b'trusted.z',b'zz'),st(W,b'',E,b'user.here',b'h'))
print('old eyes',[(x,os.getxattr('f',x)) for x in sorted(os.listxattr('f'))],os.listxattr('l',follow_symlinks=False),os.listxattr('.'))
print('get',gt(D,b'f',0,b'user.a'),gt(D,b'l',0,b'user.b'),gt(F,b'',E,b'user.c'),gt(F,None,E,b'user.d'),gt(P,b'',E,b'user.a'),gt(D,b'l',N,b'trusted.z'),gt(D,b'f',0,b'user.no'),gt(D,b'f',0,b'user.c',0),gt(D,b'f',0,b'user.c',2),gt(D,b'g',0,b'user.c'))
print('list',ls(D,b'f',0),ls(F,b'',E),ls(F,None,E),ls(D,b'l',N),ls(D,b'l',0,0),ls(D,b'f',0,3),ls(D,b'd',0),ls(W,b'',E),ls(D,b'',0),ls(99,b'',E),ls(99,b'f',0),ls(99,b'/tmp/w/f',0),ls(P,b'',E))
print('here',gt(W,b'',E,b'user.here'),gt(W,None,E,b'user.here'),rm(W,b'',E,b'user.no'),st(W,None,E,b'user.t',b'1'),rm(W,None,E,b'user.t'),st(D,None,0,b'user.t',b'1'),ls(D,None,0),st(D,b'f',1<<32,b'user.t',b'1'),rm(D,b'f',0,b'user.t'))
print('only new',st(D,b'f',0,b'user.a',b'x',1),st(D,b'f',0,b'user.q',b'x',2),st(D,b'f',0,b'user.a',b'again',2),gt(D,b'f',0,b'user.a'),st(D,b'f',0,b'user.a',b'x',4),st(D,b'f',0,b'user.a',b'x',3))
print('gone',rm(D,b'f',0,b'user.a'),rm(D,b'f',0,b'user.a'),rm(F,b'',E,b'user.b'),rm(F,None,E,b'user.c'),rm(D,b'l',N,b'trusted.z'),ls(D,b'f',0),ls(D,b'l',N),rm(D,b'g',0,b'user.a'),rm(P,b'',E,b'user.e'))
a,z,b=args(b'v',1); print('shapes',[c(463,D,b'f',0,b'user.s',a,k) for k in (0,8,15,16)],[c(463,D,b'f',0,b'user.s',args(b'v',1,0,x)[0],16+len(x)) for x in (b'\0'*8,b'\1'*8,b'\0'*4080,b'\0'*4081)],c(463,D,b'f',0,b'user.s',None,16),c(463,D,b'f',0x800,b'user.s',a,16),c(464,D,b'f',0x800,b'user.s',a,16),c(465,D,b'f',0x800,None,0),c(466,D,b'f',0x800,b'user.s'),gt(D,b'f',0,b'user.s',9,1),c(464,D,b'f',0,b'user.s',None,16))
print('names',st(D,b'f',0,b'',b'x'),st(D,b'f',0,b'user.',b'x'),st(D,b'f',0,b'nope.x',b'x'),st(D,b'f',0,b'user.'+b'n'*251,b'x'),st(D,b'f',0,b'user.big',b'v'*65537),st(D,b'f',0,b'user.'+b'm'*250,b'x'),rm(D,b'f',0,b'user.'+b'm'*250),rm(D,b'f',0,b''),gt(D,b'f',0,b'nope.x'))
r,w=os.pipe(); print('pipe',st(r,b'',E,b'user.a',b'1'),gt(r,b'',E,b'user.a'),ls(r,b'',E),rm(r,b'',E,b'user.a')); os.symlink('/proc/self/status','p'); print('proc',st(W,b'/proc/self/status',0,b'user.a',b'1'),ls(W,b'/proc/self/status',0))
os.chmod('f',0o600); os.chmod('.',0o755); acl=struct.pack('<I',2)+b''.join(struct.pack('<HHI',*x) for x in ((1,6,0xffffffff),(2,4,1000),(4,0,0xffffffff),(16,4,0xffffffff),(32,0,0xffffffff))); print('acl',st(D,b'f',0,b'system.posix_acl_access',acl),gt(D,b'f',0,b'system.posix_acl_access')==(len(acl),acl),b'system.posix_acl_access' in ls(D,b'f',0))
print(end='',flush=True)
if not os.fork():
    os.setuid(2000); print('a user',st(D,b'f',0,b'user.u',b'1'),st(F,b'',E,b'user.u',b'1'),gt(F,b'',E,b'user.s'),ls(D,b'f',0),rm(D,b'f',0,b'user.s'),st(D,b'd',0,b'trusted.x',b'1'),gt(D,b'l',N,b'trusted.z'),flush=True); os._exit(0)
os.wait(); os.system('mount -o remount,ro /tmp/w'); print('read only',st(D,b'f',0,b'user.s',b'1'),rm(D,b'f',0,b'user.s'),gt(D,b'f',0,b'user.s'))
