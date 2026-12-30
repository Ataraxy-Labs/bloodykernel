# several programs append, overwrite, cut, save and read the same files and different ones at once: every byte, every length and every time is checked.
# "writes.py DISK", as in "writes.py /dev/vda", does the same on an ext4 disk whose files may go, and looks again after it was mounted anew. SECS: how long each part runs
import ctypes, errno, fcntl, mmap, os, random, resource, signal, struct, sys, time
c = ctypes.CDLL(None, use_errno=True); DISK = sys.argv[1] if len(sys.argv) > 1 else ''
for d in ('/tmp/mem', '/tmp/disk'): os.makedirs(d, exist_ok=True)
c.mount(b'tmpfs', b'/tmp/mem', b'tmpfs', 0, None)
def m(): return c.mount(DISK.encode(), b'/tmp/disk', b'ext4', 0, None)
if DISK: assert m() == 0
SECS = float(os.environ.get('SECS', '.5')); SLACK = 0 if 'blood' in os.uname().release else 1e8 # Linux gives files the time of its last tick
S=mmap.mmap(-1,65536); bad=0; seed=int(time.time()*1000)%100000
Q=(ctypes.c_uint64*8192).from_buffer(S); g=Q.__getitem__; p=Q.__setitem__   # whole words, not bytes
def no(*a):
    p(8000,g(8000)+1)
    if g(8000)<25: os.write(1,('WRONG '+' '.join(map(str,a))[:300]+'\n').encode())
def par(fs):
    K=[]
    for f in fs:
        k=os.fork()
        if k==0:
            try: random.seed(os.getpid()+seed); f()
            except BaseException as e: no('ended by',repr(e),'line',e.__traceback__.tb_next and e.__traceback__.tb_next.tb_lineno)
            os._exit(0)
        K.append(k)
    for k in K: os.waitpid(k,0)
def till(): 
    e=time.time()+SECS
    return lambda: time.time()<e
W=lambda v,n: struct.pack('<Q',v)*(n//8)
now=time.time_ns
# 1. four programs write each its own places of one file, others read them and ask for the time, one saves
def places(d,disk):
    N=[8,304,4096,9000]; n='%s/places'%d; f=os.open(n,os.O_CREAT|os.O_RDWR|os.O_TRUNC,0o644); os.write(f,bytes(16*16384)); os.fsync(f); ctypes.memset(Q,0,64000)
    at=lambda j,i:(j*4+i)*16384+4096-150*(i%2)//8*8
    def wr(j):
        go=till(); f=os.open(n,os.O_RDWR); v=0; r=random.Random(j)
        while go():
            for _ in range(20):
                v+=1; i=r.randrange(4); k=j*4+i; p(100+k,v); t=now()
                if r.random()<.5: x=os.pwrite(f,W(v,N[i]),at(j,i))
                else: os.lseek(f,at(j,i),0); x=os.write(f,W(v,N[i]))
                if x!=N[i]: no('short',x)
                p(200+k,v); p(300+j,t)
                if r.random()<.2:
                    s=os.fstat(f).st_mtime_ns; u=now()
                    if s<t-SLACK or s>u: no(d,'time of my write',(s-t)/1e3,'us after it began,',(u-s)/1e3,'before now')
                    if os.stat(n).st_mtime_ns<s: no(d,'stat by name is older')
    def rd(j):
        go=till(); f=os.open(n,os.O_RDONLY); r=random.Random(j)
        while go():
            for _ in range(20):
                a,i=r.randrange(4),r.randrange(4); k=a*4+i; lo=g(200+k); b=os.pread(f,N[i],at(a,i)); hi=g(100+k); x=struct.unpack('<%dQ'%(N[i]//8),b)
                # a word may be read while it is written: then each of its bytes is of one of the numbers
                if (min(x)<lo or max(x)>hi) and any(y>>z&255 not in {q>>z&255 for q in range(lo,hi+1)} for y in set(x) for z in range(0,64,8)): no(d,'read',min(x),max(x),'where',lo,'to',hi,'may be')
                if r.random()<.2:
                    t=max(g(300+q) for q in range(4)); s=(os.fstat(f) if r.random()<.5 else os.stat(n)).st_mtime_ns
                    if s<t-SLACK: no(d,'time seen by another',(s-t)/1e3)
    def sv():
        go=till(); f=os.open(n,os.O_RDWR); i=0
        while go(): i+=1; [os.fsync,os.fdatasync,lambda f:os.sync()][i%3](f); time.sleep(.004)
    par([lambda j=j:wr(j) for j in range(4)]+[lambda j=j:rd(j) for j in range(2)]+[sv]*disk)
    def look(t):
        b=open(n,'rb').read()
        for j in range(4):
            for i in range(4):
                v=g(200+j*4+i)
                if b[at(j,i):at(j,i)+N[i]]!=W(v,N[i]): no(d,t,'place',j,i,'is not write',v,'but',struct.unpack('<Q',b[at(j,i):at(j,i)+8])[0])
    look('end'); os.close(f)
    if disk: s=os.stat(n); os.sync(); assert c.umount2(b'/tmp/disk',0)==0; assert m()==0; look('mounted again'); s2=os.stat(n); (s.st_mtime_ns,s.st_size)==(s2.st_mtime_ns,s2.st_size) or no(d,'time or length after mount',s.st_mtime_ns-s2.st_mtime_ns)
    return sum(g(100+k) for k in range(16))
# 2. four append records to one file, two each to its own; one saves, one reads
def grow(d,disk):
    ctypes.memset(Q,0,64000)
    def rec(j,i,n): h=b'<%d.%d.%d:'%(j,i,n); return h+bytes([65+(i+j)%26])*(n-len(h)-1)+b'>'
    def ap(j,n):
        go=till(); f=os.open(n,os.O_CREAT|os.O_WRONLY|os.O_APPEND,0o644); i=0; r=random.Random(j)
        while go():
            for _ in range(20):
                k=r.choice((20,20,40,100,300,300,1000,5000)); x=os.write(f,rec(j,i,k)) if r.random()<.8 else os.pwrite(f,rec(j,i,k),0); i+=1
                if x!=k: no('short append',x,k)
                p(100+j,i)
                if r.random()<.1 and os.lseek(f,0,1)>os.fstat(f).st_size: no(d,'place behind the end')
    def own(j,n):
        go=till(); f=os.open(n,os.O_CREAT|os.O_RDWR|os.O_TRUNC,0o644); i=0; z=0; r=random.Random(j)
        while go():
            for _ in range(20):
                k=r.choice((20,40,100,300,1000)); os.write(f,rec(j,i,k)); i+=1; z+=k
                if r.random()<.1:
                    if os.fstat(f).st_size!=z or os.stat(n).st_size!=z or os.lseek(f,0,2)!=z: no(d,'length',os.fstat(f).st_size,'not',z)
                    if os.pread(f,k+9,z-k)!=rec(j,i-1,k): no(d,'the end reads otherwise')
        p(100+j,i); p(150+j,z)
    def sv(n):
        go=till(); f=os.open(n,os.O_CREAT|os.O_RDWR,0o644)
        while go(): os.fsync(f); time.sleep(.003); os.fdatasync(f)
    def rd(n):
        go=till(); f=os.open(n,os.O_CREAT|os.O_RDONLY,0o644); q=0; h=b''
        while go():
            b=os.read(f,70000)
            if b.count(0): no(d,'zeros while it grows at',q+b.index(0),'of',os.fstat(f).st_size)
            q+=len(b)
    a='%s/log'%d; O=['%s/own%d'%(d,j) for j in (4,5)]
    try: os.unlink(a)
    except OSError: pass
    par([lambda j=j:ap(j,a) for j in range(4)]+[lambda j=j:own(j,O[j-4]) for j in (4,5)]+[lambda:rd(a)]+[lambda:sv(a)]*disk)
    def look(t):
        for n in [a]+O:
            b=open(n,'rb').read(); q=0; nx={}
            while q<len(b):
                e=b.find(b':',q,q+40); 
                try: j,i,k=map(int,b[q+1:e].split(b'.'))
                except ValueError: no(d,t,n,'no record at',q,b[q:q+30]); break
                if b[q:q+k]!=rec(j,i,k): no(d,t,n,'record',j,i,'is broken'); break
                if nx.get(j,0)!=i: no(d,t,n,'of',j,'record',i,'after',nx.get(j,0)-1); break
                nx[j]=i+1; q+=k
            for j in nx:
                if nx[j]!=g(100+j): no(d,t,n,'of',j,nx[j],'records, not',g(100+j))
    look('end')
    if disk: os.sync(); assert c.umount2(b'/tmp/disk',0)==0; assert m()==0; look('mounted again')
    return sum(g(100+k) for k in range(6))
# 3. a file is cut, grown, punched and collapsed while two write the number of the round: older numbers or somebody else's bytes must never come back
def cuts(d,disk):
    n='%s/cut'%d; f=os.open(n,os.O_CREAT|os.O_RDWR|os.O_TRUNC,0o644); go=till(); R=0; exp=[]
    while go():
        R+=1; v=R%255+1; os.ftruncate(f,0); os.lseek(f,0,0)
        def wr(j):
            h=os.open(n,os.O_RDWR|(os.O_APPEND if j==1 else 0)); r=random.Random(R*4+j)
            for _ in range(150): 
                if j==1: os.write(h,bytes([v])*r.randrange(1,700))
                else: os.pwrite(h,bytes([v])*r.randrange(1,5000),r.randrange(60000)) if r.random()<.3 else os.pwrite(h,bytes([v])*r.randrange(1,300),r.randrange(3000))
        def cut():
            r=random.Random(R)
            for _ in range(30):
                x=r.random()
                if x<.6: os.ftruncate(f,r.randrange(60000))
                elif x<.8: c.fallocate(f,3,ctypes.c_long(r.randrange(8)*4096),ctypes.c_long(4096*r.randrange(1,4)))
                elif x<.9: c.fallocate(f,8,ctypes.c_long(r.randrange(4)*4096),ctypes.c_long(4096))
                elif disk: os.fdatasync(f)
        par([lambda:wr(0),lambda:wr(1),cut]); s=os.fstat(f).st_size; b=os.pread(f,200000,0)
        if len(b)!=s or set(b)-{0,v}: no(d,'round',R,'bytes',sorted(set(b)-{0,v})[:9],'length',len(b),s)
        if R%8==0: open('%s/c%d'%(d,R),'wb').write(b); q=os.open('%s/k%d'%(d,R),os.O_CREAT|os.O_RDWR); os.write(q,b); os.ftruncate(q,len(b)//2); os.pwrite(q,b'e'*9,5); os.close(q); exp.append((R,b))
    last=os.pread(f,200000,0); os.close(f)
    if disk: os.sync(); assert c.umount2(b'/tmp/disk',0)==0; assert m()==0
    if open(n,'rb').read()!=last: no(d,'cut file after mount')
    for R_,b in exp:
        if open('%s/c%d'%(d,R_),'rb').read()!=b: no(d,'copy',R_)
        e=bytearray(b[:len(b)//2]); e[5:14]=b'e'*9
        if len(b)>40 and open('%s/k%d'%(d,R_),'rb').read()!=bytes(e): no(d,'half',R_)
    return R
# 4. a name is given to another file, or taken away, while the old one is written
def over(d,disk):
    n='%s/over'%d
    def wr(j):
        go=till(); 
        while go():
            h=os.open(n+str(j),os.O_CREAT|os.O_RDWR,0o644); os.write(h,b'o'*500); z0=os.fstat(h).st_size
            for i in range(60): os.pwrite(h,b'%08d'%i,i%50*8); 
            if os.pread(h,8,72)!=b'%08d'%59: no(d,'nameless file lost a write')
            z=os.fstat(h)
            if z.st_size!=z0: no(d,'nameless length',z.st_size)
            os.close(h)
    def mv(j):
        go=till(); i=0
        while go():
            i+=1; t='%s/new%d.%d'%(d,j,i); open(t,'wb').write(b'N'*700)
            try: os.rename(t,n+str(j))
            except OSError as e: no(e)
            b=open(n+str(j),'rb').read()
            if b[500:]!=b'N'*200: no(d,'new file under the name',b[490:510])
    par([lambda j=j:wr(j) for j in range(2)]+[lambda j=j:mv(j) for j in range(2)]); return 1
# 5. two programs share one open file and its place
def shared(d,disk):
    n='%s/shared'%d; f=os.open(n,os.O_CREAT|os.O_RDWR|os.O_TRUNC,0o644); os.write(f,bytes(400000)); 
    for app in (0,1):
        if app: os.ftruncate(f,0)
        os.lseek(f,0,0)
        def wr(j):
            for i in range(800): os.write(f,b'%c%06d;'%(97+j,i))
        par([lambda j=j:wr(j) for j in range(4)]); b=os.pread(f,4*800*8,0)
        L=[b[i:i+8] for i in range(0,len(b),8)]
        for j in range(4):
            if [x for x in L if x[:1]==b'%c'%(97+j)]!=[b'%c%06d;'%(97+j,i) for i in range(800)]: no(d,'shared place: records of',j,'lost or mixed, grows',app)
        if os.lseek(f,0,1)!=4*800*8: no(d,'shared place',os.lseek(f,0,1))
    os.close(f); return 1
# 6. rules, one after the other: each first with writes that go the quick way
def rules(d,disk):
    n='%s/rules'%d; q=lambda h,k=3:[os.pwrite(h,b'q'*100,0) for _ in range(k)]
    f=os.open(n,os.O_CREAT|os.O_RDWR|os.O_TRUNC,0o666); os.write(f,b'a'*5000); os.fchmod(f,0o666); q(f)
    def err(e,g_,*a):
        try: x=g_(*a)
        except OSError as z: x=-z.errno
        if x!=e: no(d,'rule: got',x,'not',e,'line',sys._getframe(1).f_lineno)
    # set-user-ID goes with a write of an ordinary user
    def user():
        u=os.open(n+'u',os.O_CREAT|os.O_RDWR|os.O_TRUNC,0o755); os.fchown(u,1000,1000); os.setgroups([]); os.setgid(1000); os.setuid(1000); os.write(u,b'x'*900)
        for how in (0o4755,0o2755,0o6711):
            q(u); os.fchmod(u,how); q(u,1); os.fstat(u).st_mode&0o7777==how&0o777 or no(d,'mode',oct(os.fstat(u).st_mode)); q(u)
    par([user])
    cap=bytes.fromhex('0100000200040000000000000000000000000000')
    try:
        os.setxattr(f,'user.a',b'1'); q(f); os.setxattr(f,'security.capability',cap); q(f,1)
        if 'security.capability' in os.listxattr(f): no(d,'the file kept its rights')
    except OSError as e: e.errno==errno.EOPNOTSUPP or no(d,'xattr',e)
    # the limit for files
    def lim():
        signal.signal(signal.SIGXFSZ,signal.SIG_IGN); q(f); resource.setrlimit(resource.RLIMIT_FSIZE,(150,resource.RLIM_INFINITY)); err(50,os.pwrite,f,b'z'*100,100); err(-errno.EFBIG,os.pwrite,f,b'z',150); err(-errno.EFBIG,os.pwrite,f,b'z',2000)
        resource.setrlimit(resource.RLIMIT_FSIZE,(resource.RLIM_INFINITY,)*2); err(1,os.pwrite,f,b'z',2000)
    par([lim])
    def lim2():
        k=os.fork()
        if k==0:
            signal.signal(signal.SIGXFSZ,signal.SIG_DFL)
            while 1: q(f)
        time.sleep(.02); resource.prlimit(k,resource.RLIMIT_FSIZE,(0,0)); e=time.time()+3; r=(0,0)
        while time.time()<e and not r[0]: r=os.waitpid(k,os.WNOHANG); time.sleep(.001)
        if not r[0]: no(d,'another one\'s limit has no effect'); os.kill(k,9)
        elif r[1]&127!=signal.SIGXFSZ: no(d,'limit: ended with',r)
    par([lim2])
    # a process may get the number of one that is over, and its processor; not its limit
    def lim3(lo):
        def f():
            signal.signal(signal.SIGXFSZ,signal.SIG_IGN); h=os.open(n,os.O_RDWR)
            if lo: resource.setrlimit(resource.RLIMIT_FSIZE,(150,resource.RLIM_INFINITY))
            for _ in range(150):
                k=os.fork()
                if k==0:
                    for _ in range(6):
                        x=os.pwrite(h,b'z'*100,100)
                        if x!=(50 if lo else 100): no(d,'with the limit',lo,'wrote',x); break
                    os._exit(0)
                os.waitpid(k,0)
        return f
    par([lim3(j%2) for j in range(6)])
    # O_APPEND comes and goes; read only; closed
    q(f); z=os.fstat(f).st_size; fcntl.fcntl(f,fcntl.F_SETFL,os.O_APPEND); os.pwrite(f,b'APP',0); (os.fstat(f).st_size,os.pread(f,3,z))==(z+3,b'APP') or no(d,'O_APPEND set later'); fcntl.fcntl(f,fcntl.F_SETFL,0); q(f); os.fstat(f).st_size==z+3 or no(d,'O_APPEND taken away')
    o=os.open(n,os.O_RDONLY); err(-errno.EBADF,os.pwrite,o,b'x',0); os.close(o); err(-errno.EBADF,os.pwrite,o,b'x',0); err(-errno.EINVAL,os.pwrite,f,b'x',-5); err(0,os.pwrite,f,b'',0)
    o=os.open(n,os.O_WRONLY); q(o); err(-errno.EBADF,os.read,o,5); os.close(o); r_,w_=os.pipe(); err(-errno.ESPIPE,os.pwrite,w_,b'x',0)
    # memory that is not there, ends in the middle, or was never touched
    c.mmap.restype=ctypes.c_void_p; c.mmap.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_long]; c.pwrite.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_long]; c.pwrite.restype=ctypes.c_long; c.munmap.argtypes=[ctypes.c_void_p,ctypes.c_size_t]; c.mprotect.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int]
    a=c.mmap(None,16384,3,0x22,-1,0); c.munmap(a+8192,8192); os.pwrite(f,b'A'*9000,0); os.pwrite(f,b'A'*9000,0)
    x=c.pwrite(f,a+8192,10,0); (x,ctypes.get_errno())==(-1,errno.EFAULT) or no(d,'no memory',x)
    x=c.pwrite(f,a+8100,500,10); x==92 or no(d,'half there',x); b=os.pread(f,600,0); b==b'A'*10+bytes(92)+b'A'*498 or no(d,'half there wrote',b[:120])
    x=c.pwrite(f,a+1000,6000,0); (x,os.pread(f,6001,0))==(6000,bytes(6000)+b'A') or no(d,'never touched',x)
    c.mprotect(a,4096,0); x=c.pwrite(f,a,10,0); x==-1 or no(d,'memory that is shut',x)
    # O_SYNC, O_DIRECT
    for fl in (os.O_SYNC,os.O_DSYNC):
        o=os.open(n,os.O_RDWR|fl); q(o,2); os.close(o)
    # inotify, set up after quick writes
    i=c.inotify_init1(os.O_NONBLOCK); q(f); 
    for w in (n,d):
        wd=c.inotify_add_watch(i,w.encode(),2); q(f,1)
        try: ev=os.read(i,4096)
        except OSError: ev=b''
        if not ev: no(d,'nobody was told, watching',w)
        c.inotify_rm_watch(i,wd)
        try: os.read(i,4096)
        except OSError: pass
        q(f)
    os.close(i); q(f)
    # what a stat says at once, by all roads; and utime stays what it is until the next write
    for k in range(300):
        t=now(); q(f,1); s=os.fstat(f); u=now()
        if not t-SLACK<=s.st_mtime_ns<=u or s.st_mtime_ns!=s.st_ctime_ns or os.stat(n).st_mtime_ns!=s.st_mtime_ns or os.lstat(n).st_mtime_ns!=s.st_mtime_ns: no(d,'time',s.st_mtime_ns-t,s.st_ctime_ns-t); break
        if k%3==0: os.utime(n,ns=(5,7)); os.fstat(f).st_mtime_ns==7 or no(d,'utime')
        if k%5==0: os.utime(n,ns=(5,1<<62)); os.fstat(f).st_mtime_ns==1<<62 or no(d,'utime ahead')
    # a map of the file, shared and private
    mm=mmap.mmap(f,8192); q(f); os.pwrite(f,b'MAP',4); mm[4:7]==b'MAP' or no(d,'map'); mm[4:7]=b'PAM'; os.pread(f,3,4)==b'PAM' or no(d,'map written')
    if disk: os.fsync(f); mm[4:7]=b'XYZ'; os.pwrite(f,b'1',0); os.fsync(f); os.pwrite(f,b'2',1); mm[9:10]=b'3'
    e=os.pread(f,20000,0); 
    # sealed memory
    if not disk:
        s=os.memfd_create('s',2); os.write(s,b's'*500); q(s); fcntl.fcntl(s,1033,8|4|2); err(-errno.EPERM,os.pwrite,s,b'x',0)
        s=os.memfd_create('s',2); os.write(s,b's'*500); q(s); fcntl.fcntl(s,1033,4); err(-errno.EPERM,os.pwrite,s,b'x',500); err(1,os.pwrite,s,b'x',499)
    # a file without a name is saved, then gets one: from then on the disk has to know all its pages, also those that were zeros
    if disk:
        T=os.open(d,os.O_TMPFILE|os.O_RDWR,0o644); os.write(T,bytes(12288)); q(T); os.pwrite(T,bytes(100),0); os.sync(); q(T,1); os.pwrite(T,bytes(100),0); os.sync()
        try: os.unlink(n+'t')
        except OSError: pass
        c.linkat(-100,b'/proc/self/fd/%d'%T,-100,(n+'t').encode(),0x400)==0 or no(d,'no name'); os.sync(); [os.pwrite(T,b'Q'*50,o) for _ in range(3) for o in (0,5000,9000)]; os.close(T)
    mm.close(); os.close(f)
    if disk: os.sync(); assert c.umount2(b'/tmp/disk',0)==0; assert m()==0; open(n,'rb').read()==e or no(d,'rules file after mount')
    if disk: b=open(n+'t','rb').read(); e=bytearray(12288); e[0:50]=e[5000:5050]=e[9000:9050]=b'Q'*50; b==e or no(d,'file that was nameless',[x for x in (0,5000,9000) if b[x:x+50]!=b'Q'*50],len(b))
    return 1
# 7. small files are written, cut, grown, punched and saved in any order, next to a copy in memory; the disk has to know every block of them
def blocks(d,disk):
    def one(j):
        r=random.Random(seed*8+j); go=till(); L=[]
        while go() or len(L)<20:
            n='%s/b%d.%d'%(d,j,len(L)); a=len(L)%3==2; t=len(L)%4==3; f=os.open(d if t else n,(os.O_TMPFILE if t else os.O_CREAT|os.O_TRUNC)|os.O_RDWR|(os.O_APPEND if a else 0),0o644); b=bytearray()
            def named(): c.linkat(-100,b'/proc/self/fd/%d'%f,-100,n.encode(),0x400)==0 or no(d,'no name')
            for i in range(r.randrange(3,25)):
                x=r.random(); v=bytes([r.choice((0,r.randrange(1,256),r.randrange(1,256)))])
                if t and r.random()<.15: named(); t=False
                if x<.6 or not b:
                    k=r.choice((1,9,100,700,1024,1500,3000)); at=len(b) if a or r.random()<.4 else r.randrange(len(b)+1)
                    for _ in range(r.randrange(1,4)):
                        if a: at=len(b)
                        if os.pwrite(f,v*k,at)!=k: no('short')
                        b[at:at+k]=v*k
                elif x<.75: z=r.randrange(len(b)+1); os.ftruncate(f,z); del b[z:]
                elif x<.9: z=len(b)+r.choice((3,900,2500,5000)); os.ftruncate(f,z); b+=bytes(z-len(b))
                elif x<.94: c.fallocate(f,3,ctypes.c_long(0),ctypes.c_long(4096)); z=min(4096,len(b)); b[:z]=bytes(z)
                elif disk: r.choice((os.fdatasync,lambda f:os.sync()))(f)
                if os.fstat(f).st_size!=len(b): no(d,n,'length',os.fstat(f).st_size,len(b))
            if os.pread(f,1<<20,0)!=b: no(d,n,'reads otherwise')
            if t: named()
            os.close(f); L.append(bytes(b))
            if len(L)>=400: break
        open('/tmp/mem/model%d'%j,'wb').write(b''.join(struct.pack('<Q',len(b))+b for b in L))
    par([lambda j=j:one(j) for j in range(4)]); t=0
    if disk: os.sync(); assert c.umount2(b'/tmp/disk',0)==0; assert m()==0
    for j in range(4):
        b=open('/tmp/mem/model%d'%j,'rb').read(); q=i=0
        while q<len(b):
            z=struct.unpack('<Q',b[q:q+8])[0]; e=b[q+8:q+8+z]; q+=8+z; x=open('%s/b%d.%d'%(d,j,i),'rb').read(); os.unlink('%s/b%d.%d'%(d,j,i)); i+=1; t+=1
            if x!=e: k=next((k for k in range(min(len(x),z)) if x[k]!=e[k]),-1); no(d,'file',j,i-1,'after mount: length',len(x),z,'first at',k)
    return t
# 8. files get longer page by page: what a stat, statfs and lseek say right after it, what stands behind the end, a map that somebody has, limits, and a file system that gets full
def ends(d,disk):
    n='%s/ends'%d; go=till(); r=random.Random(seed); t=0; free=lambda: os.statvfs(d).f_bfree; B=os.statvfs(d).f_bsize
    # memory that was somebody's before
    for i in range(3): open(n+'x','wb').write(b'\xee'*2000000); os.unlink(n+'x')
    while go() or t<6:
        t+=1; os.path.exists(n) and os.unlink(n); disk and os.sync(); f=os.open(n,os.O_CREAT|os.O_RDWR|os.O_TRUNC|os.O_APPEND,0o644); b=bytearray(); cut=0; u=free(); how=r.choice(((100,),(4096,),(300,1000,5000),(9000,16384,70000),(4095,1),(1,4095,4096)))
        for _ in range(12):
            for _ in range(r.randrange(1,60)):
                k=r.choice(how); v=bytes([r.randrange(1,256)])*k; b+=v
                if os.write(f,v)!=k: no('short')
            s=os.fstat(f); P=-(-len(b)//B); x=r.random()
            if s.st_size!=len(b): no(d,'length',s.st_size,len(b))
            if s.st_blocks<P*B//512 or s.st_blocks>P*B//512+(0 if not disk else 1e9 if cut else 64): no(d,'blocks',s.st_blocks,'for',P,'blocks',how)
            q=u-free()
            if (q!=P if not disk else q<P-8): no(d,'statfs: used',q,'by',P,'blocks',how)
            if os.lseek(f,len(b)-1,3)!=len(b)-1 or os.lseek(f,0,4)!=len(b): no(d,'hole in it',os.lseek(f,0,4),len(b))
            try: no(d,'data behind the end',os.lseek(f,len(b),3))
            except OSError: pass
            if x<.3 and B==4096: # what lies behind the end is zeros
                z=P*B+5; os.ftruncate(f,z); b+=bytes(z-len(b)); y=os.pread(f,9000,z-9000 if z>9000 else 0)
                if y!=b[-9000:]: no(d,'behind the end stood',set(y)-set(b[-9000:]))
            elif x<.5: z=r.randrange(len(b)); os.ftruncate(f,z); del b[z:]; cut=1 # what it leaves is given back with the next save
            elif x<.6 and disk: os.fdatasync(f)
            if len(b)>6000000: break
        if os.pread(f,len(b)+9,0)!=b: no(d,'reads otherwise',how)
        os.close(f)
    e=bytes(b); os.unlink(n+'l') if os.path.exists(n+'l') else 0
    # somebody has it mapped, far behind its end, and sees each byte that is there
    f=os.open(n+'m',os.O_CREAT|os.O_RDWR|os.O_TRUNC,0o644); os.write(f,b'M'); N=1<<21; ctypes.memset(Q,0,64000)
    def wr():
        while os.lseek(f,0,1)<N-3000: os.write(f,b'M'*777)
        p(1,1)
    def rd():
        h=os.open(n+'m',os.O_RDONLY); at=0; h2=ctypes.c_void_p; c.mmap.restype=h2; c.mmap.argtypes=[h2,ctypes.c_size_t,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_long]; a=c.mmap(None,N,1,1,h,0)
        while 1:
            over=g(1); z=os.fstat(h).st_size; y=ctypes.string_at(a+at,z-at)
            if y.count(b'M')!=len(y): no(d,'map of a file that grows: not there at',at+next(i for i in range(len(y)) if y[i]!=77),'of',z); break
            at=max(z-3000,0)
            if over: break
    par([wr,rd,rd]); os.close(f); os.unlink(n+'m')
    # its list of pages is long and was only looked at so far
    f=os.open(n+'w',os.O_CREAT|os.O_RDWR|os.O_TRUNC|os.O_APPEND,0o644); os.write(f,b'0'); os.ftruncate(f,8000*4096); h=os.open(n+'w',os.O_WRONLY); os.pwrite(h,b'0',400000); os.close(h); [os.pread(f,1,o*4096) for o in range(0,8000,300)]
    os.ftruncate(f,5000*4096); [os.write(f,b'w'*4096) for _ in range(2200)]; b=os.pread(f,2200*4096,5000*4096); b==b'w'*(2200*4096) or no(d,'behind a long hole',len(b),b.count(b'w')); any(os.pread(f,3000*4096,1000*4096)) and no(d,'a hole is full'); os.close(f); os.unlink(n+'w')
    # limits that end in a page that is not there yet
    def lim():
        signal.signal(signal.SIGXFSZ,signal.SIG_IGN); h=os.open(n+'r',os.O_CREAT|os.O_RDWR|os.O_TRUNC,0o644); [os.write(h,b'r'*1000) for _ in range(8)]; resource.setrlimit(resource.RLIMIT_FSIZE,(12288,resource.RLIM_INFINITY)); x=0
        try:
            while 1: x+=os.write(h,b'r'*1500)
        except OSError as z: z.errno==errno.EFBIG or no(d,'limit',z)
        (x,os.fstat(h).st_size)==(4288,12288) or no(d,'limit',x,os.fstat(h).st_size); os.close(h); os.unlink(n+'r')
    par([lim])
    if not disk:
        s=os.memfd_create('s',2); [os.write(s,b's'*4096) for _ in range(4)]; fcntl.fcntl(s,1033,4)
        try: os.write(s,b'x'); no('a sealed file grew')
        except OSError as z: z.errno==errno.EPERM or no('seal',z)
        # exactly as much goes in as there is room for, by one or by four
        for four in (1,4,4,4):
            os.makedirs(MEM+'/full',exist_ok=True); assert c.mount(b'tmpfs',(MEM+'/full').encode(),b'tmpfs',0,b'size=1200k')==0; ctypes.memset(Q,0,64000)
            def fill(j):
                h=os.open(MEM+'/full/%d'%j,os.O_CREAT|os.O_RDWR|os.O_APPEND,0o644); r=random.Random(j+t); k=0
                while 1:
                    v=b'%c'%(97+j)*r.choice((100,300,5000) if four>1 else (300,))
                    try: k+=os.write(h,v)
                    except OSError as z: z.errno==errno.ENOSPC or no('full',z); break
                p(10+j,k); os.fstat(h).st_size==k or no('full: length',os.fstat(h).st_size,k)
            par([lambda j=j:fill(j) for j in range(four)]); s=os.statvfs(MEM+'/full'); L=[os.stat(MEM+'/full/%d'%j) for j in range(four)]
            if s.f_bfree!=0 or sum(x.st_blocks for x in L)!=2400 or sum(-(-x.st_size//4096) for x in L)!=300: no('full by',four,'free',s.f_bfree,[(x.st_size,x.st_blocks) for x in L])
            for j in range(four): open(MEM+'/full/%d'%j,'rb').read()==b'%c'%(97+j)*g(10+j) or no('full: bytes of',j); os.unlink(MEM+'/full/%d'%j)
            os.statvfs(MEM+'/full').f_bfree==300 or no('not all came back',os.statvfs(MEM+'/full').f_bfree); assert c.umount2((MEM+'/full').encode(),0)==0
    else:
        # a disk that gets full: what was taken is there after a new mount
        s=os.statvfs(d); h=os.open(n+'f',os.O_CREAT|os.O_RDWR,0o644); ctypes.memset(Q,0,64000); left=2000
        while os.statvfs(d).f_bfree>left+200:
            z=os.fstat(h).st_size; k=min(os.statvfs(d).f_bfree-left,30000)*s.f_bsize
            if c.fallocate(h,0,ctypes.c_long(z),ctypes.c_long(k)): break
        os.sync(); u=os.statvfs(d).f_bfree
        def fill(j):
            h=os.open(n+'f%d'%j,os.O_CREAT|os.O_RDWR|os.O_APPEND|os.O_TRUNC,0o644); r=random.Random(j+t); k=0
            while 1:
                try: k+=os.write(h,b'%c'%(97+j)*r.choice((100,300,5000)))
                except OSError as z: z.errno==errno.ENOSPC or no(d,'full',z); break
            p(10+j,k)
            try: os.fsync(h)
            except OSError as z: no(d,'full: fsync',z)
        par([lambda j=j:fill(j) for j in range(4)]); z=sum(g(10+j) for j in range(4))
        if ('blood' in os.uname().release and z<(u-400)*s.f_bsize) or z>u*s.f_bsize: no(d,'full at',z//s.f_bsize,'blocks of',u)
        os.close(h); os.sync(); assert c.umount2(d.encode(),0)==0; assert m()==0
        for j in range(4): open(n+'f%d'%j,'rb').read()==b'%c'%(97+j)*g(10+j) or no(d,'full: bytes of',j,'after mount',os.stat(n+'f%d'%j).st_size,g(10+j)); os.unlink(n+'f%d'%j)
        os.unlink(n+'f'); open(n,'rb').read()==e or no(d,'the last one after mount')
    return t
MEM = '/tmp/mem'
for w in (places, grow, cuts, over, shared, blocks, rules, ends):
    for d, disk in (('/tmp/mem', 0), ('/tmp/disk', 1))[:2 if DISK else 1]:
        b = g(8000); w(d, disk); print(w.__name__, 'on a disk' if disk else 'in memory', 'right' if g(8000) == b else 'wrong', flush=True); seed += 1
