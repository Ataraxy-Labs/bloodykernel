# the older iptables: whole tables by setsockopt, how they are checked, and what they do to packets. Prints the same on Linux and on Bloody Kernel
import socket,struct,os,errno,ctypes
L=ctypes.CDLL(None,use_errno=True); L.unshare(0x40000000)
def E(f,*a):
    try: return f(*a)
    except OSError as e: return errno.errorcode[e.errno]
os.system('ip link set lo up 2>/dev/null')
import fcntl
q=socket.socket(); fcntl.ioctl(q,0x8914,struct.pack('16sH14x',b'lo',1)); q.close()
S={2:socket.socket(socket.AF_INET,socket.SOCK_DGRAM),10:socket.socket(socket.AF_INET6,socket.SOCK_DGRAM)}; LV={2:0,10:41}
def info(name,fam=2,n=84):
    r=E(S[fam].getsockopt,LV[fam],64,n) if 0 else sockget(fam,64,name.encode().ljust(32,b'\0').ljust(n,b'\0'))
    if isinstance(r,str): return r
    r=struct.unpack('32sI5I5III',r); return (r[0].rstrip(b'\0').decode(),r[1],r[2:7],r[7:12],r[12],r[13])
def sockget(fam,opt,b):
    c=ctypes.create_string_buffer(b,len(b)); l=ctypes.c_int(len(b)); r=L.getsockopt(S[fam].fileno(),LV[fam],opt,c,ctypes.byref(l))
    if r<0: return errno.errorcode[ctypes.get_errno()]
    return c.raw if opt in (64,65) else r
def entries(name,fam=2):
    i=info(name,fam)
    r=sockget(fam,65,name.encode().ljust(32,b'\0')+struct.pack('Q',i[5])+bytes(i[5])); return r if isinstance(r,str) else r[40:]
def ext(name,rev,data): d=data+bytes(-len(data)%8); return struct.pack('H29sB',32+len(d),name.encode(),rev)+d
def std(v): return struct.pack('H29sBi4x',40,b'',0,v)
def ip4(src='0.0.0.0/0',dst='0.0.0.0/0',i='',o='',proto=0,fl=0,inv=0):
    A=lambda x: socket.inet_aton(x.split('/')[0]); M=lambda x: struct.pack('>I',(0xffffffff<<(32-int(x.split('/')[1])))&0xffffffff)
    n=lambda x: x.rstrip('+').encode().ljust(16,b'\0'); m=lambda x: (b'\xff'*(len(x)-1 if x.endswith('+') else len(x)+1) if x else b'').ljust(16,b'\0')
    return A(src)+A(dst)+M(src)+M(dst)+n(i)+n(o)+m(i)+m(o)+struct.pack('HBB',proto,fl,inv)
def ent(target,matches=b'',ip=None,**k): return (ip or ip4(**k))+struct.pack('=IHHIQQ',0,112+len(matches),112+len(matches)+len(target),0,0,0)+matches+target
ERR=ent(struct.pack('H29sB30s2x',64,b'ERROR',0,b'ERROR'))
def head(name): return ent(struct.pack('H29sB30s2x',64,b'ERROR',0,name))
A,D,R=-2,-1,-5
HK={'filter':(1,2,3),'nat':(0,1,3,4),'raw':(0,3),'mangle':(0,1,2,3,4)}
def table(name,rules={},chains=[],pol={}):
    # chains first by name, so that jumps can be said with a function of the offsets
    off={}; o=0; lay=[]
    for h in HK[name]: 
        r=rules.get(h,[]); lay.append((h,r))
    def size(r): return sum(len(x) if isinstance(x,bytes) else x[0] for x in r)
    he=[0]*5; un=[0]*5; P=152
    for h,r in lay: he[h]=o; o+=size(r); un[h]=o; o+=P
    for n,r in chains: o+=len(head(n)); off[n]=o; o+=size(r)+P
    b=b''; k=0
    for h,r in lay:
        for x in r: b+=x if isinstance(x,bytes) else x[1](off); k+=1
        b+=ent(std(pol.get(h,A))); k+=1
    for n,r in chains:
        b+=head(n); k+=1
        for x in r: b+=x if isinstance(x,bytes) else x[1](off); k+=1
        b+=ent(std(R)); k+=1
    return [name.encode(),sum(1<<h for h in HK[name]),k+1,he,un,b+ERR]
def put(t,cnt=None,cut=0,more=0,ptr=None):
    name,v,k,he,un,b=t; n=info(name.decode()); n=n[4] if isinstance(n,tuple) else 1; n=n if cnt is None else cnt; old=ctypes.create_string_buffer(max(n,1)*16 if n<9999 else 16)
    raw=struct.pack('32sIII5I5IIQ',name,v,k,len(b)+more,*he,*un,n,ctypes.addressof(old) if ptr is None else ptr)+b; raw=raw[:len(raw)-cut]
    r=L.setsockopt(S[2].fileno(),0,64,raw,len(raw)); return r if r>=0 else errno.errorcode[ctypes.get_errno()]
def jump(n,**k): return (152,lambda off: ent(std(off[n]),**k))
print('new tables',[info(x) for x in ('filter','nat','mangle','raw')],info('nosuch'),info('filter',10),info('nat',10))
b=entries('filter'); print('as made',len(b),b.hex()); print('six',entries('filter',10).hex())
print('asking wrong',sockget(2,64,b'filter'.ljust(83,b'\0')),sockget(2,65,b'filter'.ljust(39,b'\0')),sockget(2,65,b'filter'.ljust(32,b'\0')+struct.pack('Q',8)),sockget(2,65,b'filter'.ljust(32,b'\0')+struct.pack('Q',8)+bytes(8)),sockget(2,65,b'nosuch'.ljust(32,b'\0')+struct.pack('Q',8)+bytes(8)))
rev=lambda o,n,r,f=2: sockget(f,o,struct.pack('29sB',n,r))
print('revisions',rev(66,b'conntrack',9),rev(66,b'conntrack',3),rev(66,b'multiport',1),rev(66,b'nosuch',0),rev(67,b'MARK',2),rev(67,b'DNAT',0),rev(67,b'nosuch',1),rev(68,b'conntrack',3,10),rev(69,b'REJECT',0,10),sockget(2,66,b'tcp\0'))
print('same back',put(table('filter')),entries('filter')==b)
t=table('filter'); 
def bad(**k):
    u=list(t); u[3]=list(t[3]); u[4]=list(t[4])
    for a,v in k.items():
        if a=='num': u[2]=v
        if a=='valid': u[1]=v
        if a=='name': u[0]=v
        if a=='head': u[3][v[0]]=v[1]
        if a=='under': u[4][v[0]]=v[1]
        if a=='at': x=bytearray(u[5]); x[v[0]:v[0]+len(v[1])]=v[1]; u[5]=bytes(x)
    return put(u)
print('refused',bad(num=3),bad(num=5),bad(valid=6),bad(valid=31),bad(name=b'nosuch'),bad(head=(1,8)),bad(head=(2,0)),bad(under=(2,0)),bad(under=(1,304)),put(t,cnt=0),put(t,cnt=3),put(t,cnt=0x7fffffff),put(t,cut=8),put(t,cut=600),put(t,more=8),put(t,ptr=8))
print('entries',[bad(at=x) for x in ((88,b'\0\0'),(90,b'\0\0'),(90,b'\x97\0'),(82,b'\4'),(83,b'\x80'),(112,b'\x08'),(112,b'\x60'),(144,struct.pack('i',0)),(144,struct.pack('i',-3)),(144,struct.pack('i',-9)),(144,struct.pack('i',5)),(144,struct.pack('i',0x7ffffff0)),(114,b'NOPE'),(80,b'\6'))])
one=lambda *r,**k: put(table('filter',{3:list(r)},**k))
tcp=lambda d,s=(0,65535),inv=0: ext('tcp',0,struct.pack('HHHHBBBB',*s,d,d,0,0,0,inv))
print('extensions',one(ent(std(D),tcp(80),proto=6)),one(ent(std(D),tcp(80),proto=17)),one(ent(std(D),tcp(80))),one(ent(std(D),ext('nosuch',0,bytes(8)))),one(ent(std(D),ext('tcp',7,bytes(16)),proto=6)),one(ent(std(D),ext('tcp',0,bytes(24)),proto=6)),one(ent(ext('NOSUCH',0,bytes(8)))),one(ent(ext('DNAT',2,bytes(48)))),one(ent(ext('REJECT',0,bytes(8)))),one(ent(std(D),ext('state',0,bytes(8)))),one(ent(std(D),ext('comment',0,b'why'.ljust(256,b'\0')))))
print('nat',[put(table('nat',{h:[ent(ext(n,r,d))]})) for h,n,r,d in ((4,'MASQUERADE',0,struct.pack('IIIIHH',1,0,0,0,0,0)),(4,'MASQUERADE',0,bytes(20)),(3,'MASQUERADE',0,struct.pack('IIIIHH',1,0,0,0,0,0)),(3,'REJECT',0,bytes(8)),(4,'DNAT',2,bytes(48)),(1,'SNAT',1,bytes(40)))])
print('ways',one(jump('a'),chains=[(b'a' if 0 else 'a',[])]) if 0 else [one(jump(b'a'),chains=[(b'a',[])]),one(jump(b'a'),chains=[(b'a',[jump(b'b')]),(b'b',[jump(b'a')])]),one(jump(b'a'),chains=[(b'a',[jump(b'a')])]),one(jump(b'a'),jump(b'b'),chains=[(b'a',[jump(b'b')]),(b'b',[ent(std(R),proto=6)])])])
x=entries('filter'); m=[]; o=0
while o<len(x): m.append(struct.unpack_from('I',x,o+92)[0]); o+=struct.unpack_from('H',x,o+90)[0]
print('who leads there',m)
c=info('filter')[4]; add=lambda n,k,cut=0: (lambda raw: (L.setsockopt(S[2].fileno(),0,65,raw,len(raw)-cut),errno.errorcode.get(ctypes.get_errno()))[0:2])(b'filter'.ljust(32,b'\0')+struct.pack('Q',n)+struct.pack('QQ',3,400)*k)
print('counters',add(c,c)[0],add(c,c)[0],add(c+1,c+1),add(c,c,8),struct.unpack_from('QQ',entries('filter'),96))
# what the rules do
srv=socket.socket(); srv.bind(('127.0.0.1',0)); srv.listen(9); port=srv.getsockname()[1]; other=socket.socket(); other.bind(('127.0.0.1',0)); other.listen(9); op=other.getsockname()[1]
def con(p=port,a='127.0.0.1'):
    c=socket.socket(); c.settimeout(.3)
    try: c.connect((a,p)); r='in'
    except socket.timeout: r='silent'
    except OSError as e: r=errno.errorcode[e.errno]
    if r=='in':
        for s in (srv,other):
            s.setblocking(False)
            try: s.accept()[0].close(); r='srv' if s is srv else 'other'
            except BlockingIOError: pass
    c.close(); return r
be=lambda p: struct.pack('>H',p)
do=lambda *r,**k: (one(*r,**k),con(),con(op))
print('open',(one(),con(),con(op)))
print('drop',do(ent(std(D),tcp(port),proto=6)))
print('reject',do(ent(ext('REJECT',0,struct.pack('I',7)),tcp(port),proto=6)),do(ent(ext('REJECT',0,struct.pack('I',3)),tcp(port),proto=6)))
print('not',do(ent(std(D),tcp(port,inv=2),proto=6)),do(ent(std(D),proto=6,inv=0x40)),do(ent(std(D),dst='10.0.0.0/8',inv=16)),do(ent(std(D),o='lo')),do(ent(std(D),o='l+')),do(ent(std(D),o='eth0')),do(ent(std(D),i='lo')))
print('order',do(ent(std(A),tcp(port),proto=6),ent(std(D))),(put(table('filter',{3:[ent(std(A),tcp(port),proto=6)]},pol={3:D})),con(),con(op)))
print('chains',do(jump(b'a'),ent(std(D)),chains=[(b'a',[ent(std(A),tcp(port),proto=6)])]),do(jump(b'a'),chains=[(b'a',[ent(std(R),tcp(port),proto=6),ent(std(D))])]),do(jump(b'a',fl=2),ent(std(D)),chains=[(b'a',[])]),do(jump(b'a'),ent(std(D),tcp(op),proto=6),chains=[(b'a',[jump(b'b',fl=2),ent(std(D))]),(b'b',[])]))
print('ports',do(ent(std(D),ext('multiport',1,struct.pack('BB15H15BB',1,2,1,port,*[0]*13,*[0]*15,0)),proto=6)),do(ent(std(D),ext('multiport',1,struct.pack('BB15H15BB',1,2,1,65535,*[0]*13,1,*[0]*14,0)),proto=6)))
print('new ones',do(ent(std(D),ext('state',0,struct.pack('I',8)))),do(ent(std(D),ext('state',0,struct.pack('I',2)),i='nolink')))
print('incoming',(put(table('filter',{1:[ent(std(D),tcp(port),i='lo',proto=6)]})),con(),con(op)),(put(table('filter',{1:[ent(std(D),o='lo')]})),con()),(put(table('filter',{2:[ent(std(D))]})),con()))
one()
dn=lambda ip,p: ext('DNAT',1,struct.pack('I',3)+socket.inet_aton(ip)+bytes(12)+socket.inet_aton(ip)+bytes(12)+be(p)*2)
print('moved',(put(table('nat',{3:[ent(dn('127.0.0.1',op),tcp(port),proto=6)]})),con(),con(op)),(put(table('nat',{3:[ent(ext('REDIRECT',0,struct.pack('IIII',1,2,0,0)+be(port)*2),tcp(9),proto=6)]})),con(9),con(op)))
print('gone',put(table('nat')),con(),con(9))
print('mark',put(table('mangle',{3:[ent(ext('MARK',2,struct.pack('II',5,0xffffffff)),tcp(port),proto=6)]})),do(ent(std(D),ext('mark',1,struct.pack('III',5,0xffffffff,0)))))
one(); put(table('mangle')); print('raw first',put(table('raw',{3:[ent(std(D),tcp(port),proto=6)]})),con(),con(op),put(table('raw')),con())
import sys; sys.stdout.flush()
if os.fork()==0:
    os.setuid(1000); print('a user',info('filter'),put(table('filter'),cnt=4),rev(66,b'tcp',0),flush=True); os._exit(0)
os.wait()
L.unshare(0x40000000); S={2:socket.socket(socket.AF_INET,socket.SOCK_DGRAM)}; print('another network',info('filter'))
