# Call filters: what one refuses by number, by argument, together with others, for one thread, after fork and exec. Each call three times, as it may be answered another way when it comes again.
import ctypes,os,struct,sys,threading,errno,signal
L=ctypes.CDLL(None,use_errno=True); L.syscall.restype=ctypes.c_long
if not os.path.exists('/proc/self'): os.makedirs('/proc',exist_ok=True); L.mount(b'proc',b'/proc',b'proc',0,None)
def sc(n,*a):
    ctypes.set_errno(0); r=L.syscall(ctypes.c_long(n),*[ctypes.c_long(x) if isinstance(x,int) else x for x in a]); return r if r>=0 else -ctypes.get_errno()
def ins(c,jt,jf,k): return struct.pack('<HBBI',c,jt,jf,k&0xffffffff)
LD=lambda o: ins(0x20,0,0,o); JEQ=lambda k,t,f: ins(0x15,t,f,k); RET=lambda k: ins(6,0,0,k)
OK=0x7fff0000; ERR=lambda e: 0x50000|e
def load(b,flags=0):
    L.prctl(38,1,0,0,0); buf=ctypes.create_string_buffer(b,len(b)); p=ctypes.create_string_buffer(struct.pack('<HxxxxxxQ',len(b)//8,ctypes.addressof(buf)),16); return sc(317,1,flags,p)
def deny(nr,e): return LD(0)+JEQ(nr,0,1)+RET(ERR(e))+RET(OK)
def deny_arg(nr,i,v,e): return LD(0)+JEQ(nr,0,3)+LD(16+8*i)+JEQ(v,0,1)+RET(ERR(e))+RET(OK)
def land(): return LD(4)+JEQ(0xc000003e,1,0)+RET(ERR(1))+LD(0)+ins(0x54,0,0,0xbfffffff)+JEQ(425,0,1)+RET(ERR(1))+RET(OK)
f=os.open('/tmp/f',os.O_RDWR|os.O_CREAT); os.write(f,b'0123456789'); st=ctypes.create_string_buffer(256); bf=ctypes.create_string_buffer(64); r_,w_=os.pipe(); os.set_blocking(r_,False); os.set_blocking(w_,False)
P=ctypes.create_string_buffer(120)
def all_():
    o=[]
    for _ in range(3):
        o.append((sc(8,f,0,0),sc(0,f,bf,4),sc(17,f,bf,4,2),sc(1,f,b'x',1),sc(5,f,st),sc(4,b'/tmp/f',st),sc(6,b'/tmp/f',st),sc(262,-100,b'/tmp/f',st,0),sc(262,f,b'',st,0x1000),sc(332,f,b'',0x1000,0x7ff,st),sc(21,b'/tmp/f',4),sc(21,b'/tmp/none',4),sc(269,-100,b'/tmp/f',4,0),sc(16,f,0x5401,st),
          sc(14,0,0,st,8),sc(13,10,0,st,8),sc(24),sc(228,1,st),sc(318,bf,8,0),sc(202,P,129,1),sc(39)>0,sc(110)>=0,sc(102),sc(107),sc(104),sc(108),sc(186)>0,sc(425,4,P)>=0 or sc(425,4,P)))
        sc(1,w_,b'p',1); g=sc(2,b'/tmp/f',0,0); h=sc(257,-100,b'/tmp/f',0,0); o.append((g if g<0 else 'fd',h if h<0 else 'fd',sc(3,g) if g>=0 else 0,sc(3,h) if h>=0 else 0,sc(0,r_,bf,1)))
    return o
def case(name,fn):
    sys.stdout.flush(); r,w=os.pipe(); p=os.fork()
    if p==0:
        try: out=repr(fn())
        except BaseException as e: out='raised '+repr(e)
        os.write(1,('%s %s\n'%(name,out)).encode()); os._exit(0)
    s=os.waitpid(p,0)[1]
    if s: print(name,'ended',s)
    os.close(r); os.close(w)
def w(*fs):
    def g(): return [load(x) for x in fs],all_()
    return g
case('none',all_)
case('land',w(land()))
NR=[0,1,2,3,4,5,6,8,13,14,16,17,21,24,39,102,104,107,108,110,186,202,228,257,262,269,318,332]
for n in NR: 
    if n not in(1,): case('no %d'%n,w(deny(n,77)))
case('no write to f',w(deny_arg(1,0,f,78)))
for n,i,v in [(0,0,f),(0,2,4),(5,0,f),(8,2,0),(3,0,3),(17,3,2),(262,3,0x1000),(21,1,4),(14,0,0),(202,1,129),(228,0,1),(318,1,8)]: case('no %d where %d is %d'%(n,i,v),w(deny_arg(n,i,v,79)))
case('two, first refuses',w(deny(5,70),land())); case('two, second refuses',w(land(),deny(5,71))); case('two refuse, the lower',w(deny(5,72),deny(5,71)))
case('late',lambda:(all_()[:2],load(deny(0,80)),all_()[:2],load(deny(8,81)),all_()[:2]))
def kid(): 
    r=load(deny(8,82)); p=os.fork()
    if p==0: os.write(1,('  child %r\n'%(all_()[:2],)).encode()); load(deny(5,83)); os.write(1,('  child, more %r\n'%(all_()[:2],)).encode()); os._exit(0)
    os.waitpid(p,0); return r,all_()[:2]
case('fork',kid)
def ex():
    load(deny(39,84)); p=os.fork()
    if p==0: os.execv(sys.executable,[sys.executable,'-c','import ctypes;L=ctypes.CDLL(None,use_errno=True);print("  after exec",[ (L.syscall(39),ctypes.get_errno()) for _ in range(3)],flush=True)'])
    return os.waitpid(p,0)[1]
case('exec',ex)
def thr():
    o={}; a=threading.Event(); b=threading.Event()
    def t(): o['load']=load(deny(8,85)); a.set(); b.wait(); o['thread']=[sc(8,f,0,0) for _ in range(4)]
    x=threading.Thread(target=t); x.start(); a.wait(); o['main']=[sc(8,f,0,0) for _ in range(4)]; b.set(); x.join(); o['main after']=[sc(8,f,0,0) for _ in range(4)]; return o
case('one thread',thr)
def sync():
    o={}; a=threading.Event(); b=threading.Event()
    def t(): a.set(); b.wait(); o['thread']=[sc(8,f,0,0) for _ in range(4)]
    x=threading.Thread(target=t); x.start(); a.wait(); o['load']=load(deny(8,86),1); b.set(); x.join(); o['main']=[sc(8,f,0,0) for _ in range(4)]; return o
case('all threads',sync)
def trap():
    got=[]; signal.signal(signal.SIGSYS,lambda *a:got.append('SIGSYS')); load(LD(0)+JEQ(5,0,1)+RET(0x30000)+RET(OK)); [sc(5,f,st) for _ in range(3)]; return got,sc(8,f,0,0)
case('trap',trap); case('kill',lambda:(load(LD(0)+JEQ(5,0,1)+RET(0x80000000)+RET(OK)),sc(8,f,0,0),sc(5,f,st)))
