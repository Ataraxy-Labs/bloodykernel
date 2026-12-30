# WireGuard: two devices in two networks of this machine, and one against a peer written here, after the paper, that also sends what has to be refused
import os,sys,socket,struct,time,hashlib,hmac,ctypes,errno,select,threading,base64
L=ctypes.CDLL(None,use_errno=True)
def say(*a): print(*a,flush=True)
def sh(c): return os.system(c+' >/dev/null 2>&1')
if os.path.isdir('/m'):
    for m in 'libcurve25519-generic curve25519-x86_64 libcurve25519 libchacha chacha-x86_64 libpoly1305 poly1305-x86_64 libchacha20poly1305 udp_tunnel ip6_udp_tunnel veth wireguard'.split(): sh('/bin/busybox insmod /m/%s.ko'%m)

# ---- networks: each is an open file, and a call is made inside one of them
def unshare():
    if L.unshare(0x40000000): raise OSError(ctypes.get_errno(),'unshare')
    return os.open('/proc/thread-self/ns/net',os.O_RDONLY)
home=os.open('/proc/thread-self/ns/net',os.O_RDONLY)
def inside(n): L.setns(n,0x40000000)
A=unshare(); B=unshare(); C=unshare()

# ---- netlink, by hand: there is no `wg` and maybe no `ip` here
def at(k,v):
    if isinstance(v,int): v=struct.pack('I',v)
    if isinstance(v,str): v=v.encode()+b'\0'
    return struct.pack('HH',len(v)+4,k)+v+b'\0'*(-len(v)%4)
def ats(b,i=0):
    o=[]
    while i+4<=len(b):
        l,k=struct.unpack_from('HH',b,i)
        if l<4: break
        o.append((k&0x3fff,b[i+4:i+l])); i+=l+3&~3
    return o
def ask(proto,kind,flags,body):
    s=socket.socket(16,3,proto); s.bind((0,0)); s.send(struct.pack('IHHII',len(body)+16,kind,flags|1,7,0)+body); o=[]
    while True:
        b=s.recv(65536); i=0
        while i<len(b):
            l,k,f,_,_=struct.unpack_from('IHHII',b,i); d=b[i+16:i+l]; i+=l+3&~3
            if k in (2,3):
                e=struct.unpack_from('i',d)[0] if len(d)>=4 else 0; s.close()
                if e<0: raise OSError(-e,os.strerror(-e))
                return o
            o.append(d)
            if not f&2 and not flags&4: s.close(); return o
def tr(f,*a,**k):
    try: return f(*a,**k)
    except TimeoutError: return 'nothing'
    except OSError as e: return errno.errorcode[e.errno]
def index(n): return socket.if_nametoindex(n)
def link(name,kind,data=b'',more=b''): ask(0,16,0x605,struct.pack('BxHiII',0,0,0,0,0)+at(3,name)+more+at(18,at(1,kind)+(at(2,data) if data else b'')))
def switch(name,on=1): ask(0,16,5,struct.pack('BxHiII',0,0,index(name),on,1))
def move(name,n): ask(0,16,5,struct.pack('BxHiII',0,0,index(name),0,0)+at(28,n))
def gone(name): ask(0,17,5,struct.pack('BxHiII',0,0,index(name),0,0))
def ip(name,a,l): b=socket.inet_pton(10 if ':' in a else 2,a); ask(0,20,0x605,struct.pack('BBBBi',10 if ':' in a else 2,l,2,0,index(name))+at(2,b)+at(1,b))
def way(name,a,l): b=socket.inet_pton(2,a); ask(0,24,0x605,struct.pack('BBBBBBBBI',2,l,0,0,254,4,253,1,0)+at(1,b)+at(4,index(name)))
def about(name):
    d=ask(0,18,0,struct.pack('BxHiII',0,0,index(name),0,0))[0]; t,_,fl=struct.unpack_from('<HiI',d,2); a=dict(ats(d,16))
    return t,hex(fl),struct.unpack('I',a[4])[0],ats(a[18])[0][1],1 in a
def family(): d=dict(ats(ask(16,16,0,struct.pack('BBH',3,1,0)+at(2,'wireguard'))[0],4)); return struct.unpack('H',d[1])[0],struct.unpack('I',d[3])[0],struct.unpack('I',d[5])[0],[tuple(struct.unpack('I',v)[0] for _,v in ats(x)) for _,x in ats(d[6])]
def end(a,p): return struct.pack('!HH',0,p).replace(b'\0\0',struct.pack('H',10 if ':' in a else 2),1)+(b'\0'*4+socket.inet_pton(10,a)+b'\0'*4 if ':' in a else socket.inet_pton(2,a)+b'\0'*8)
def peer(key,ips=(),psk=None,to=None,keep=None,flags=0):
    b=at(1,key)
    if psk: b+=at(2,psk)
    if flags: b+=at(3,flags)
    if to: b+=at(4,end(*to))
    if keep is not None: b+=at(5,struct.pack('H',keep))
    if ips: b+=at(0x8009,b''.join(at(0x8000,at(1,struct.pack('H',10 if ':' in a else 2))+at(2,socket.inet_pton(10 if ':' in a else 2,a))+at(3,bytes([int(l)]))) for a,l in (x.split('/') for x in ips)))
    return at(0x8000,b)
def wset(name,key=None,port=None,peers=b'',flags=None,raw=b''):
    b=(at(2,name) if name else b'')+raw
    if key is not None: b+=at(3,key)
    if port is not None: b+=at(6,struct.pack('H',port))
    if flags is not None: b+=at(5,flags)
    if peers: b+=at(0x8008,peers)
    ask(16,F[0],5,struct.pack('BBH',1,1,0)+b)
def wget(name):
    o={'peers':{}}
    for d in ask(16,F[0],0x300,struct.pack('BBH',0,1,0)+at(2,name)):
        for k,v in ats(d,4):
            if k==8:
                for _,p in ats(v):
                    p=ats(p); q=o['peers'].setdefault(dict(p)[1],{'ips':[]})
                    for j,x in p:
                        if j==9:
                            for _,y in ats(x): y=dict(ats(y)); q['ips'].append('%s/%d'%(socket.inet_ntop(struct.unpack('H',y[1])[0],y[2]),y[3][0]))
                        else: q[j]=x
            else: o[k]=v
    return o
def seen(name,key): p=wget(name)['peers'][key]; return struct.unpack('Q',p[7])[0],struct.unpack('Q',p[8])[0]

# ---- the primitives, and the protocol from the paper
P=2**255-19
def mul(k,u):
    k=int.from_bytes(k,'little')&~7&~(128<<248)|64<<248; u=int.from_bytes(u,'little')&(1<<255)-1; a,b,c,d,s=1,0,u,1,0
    for t in range(254,-1,-1):
        if s^(k>>t&1): a,c=c,a; b,d=d,b
        s=k>>t&1; e=a+b; f=a-b; g=e*e%P; h=f*f%P; i=g-h; j=(c-d)*e%P; l=(c+d)*f%P; c=(j+l)**2%P; d=u*(j-l)**2%P; a=g*h%P; b=i*(g+121665*i)%P
    if s: a,b,c,d=c,d,a,b
    return (a*pow(b,P-2,P)%P).to_bytes(32,'little')
def pub(k): return mul(k,b'\x09'+b'\0'*31)
def rot(v,n): return (v<<n|v>>32-n)&0xffffffff
def block(key,c,nonce):
    s=[0x61707865,0x3320646e,0x79622d32,0x6b206574,*struct.unpack('<8I',key),c,*struct.unpack('<3I',nonce)]; x=s[:]
    for _ in range(10):
        for a,b,c,d in ((0,4,8,12),(1,5,9,13),(2,6,10,14),(3,7,11,15),(0,5,10,15),(1,6,11,12),(2,7,8,13),(3,4,9,14)):
            x[a]=x[a]+x[b]&0xffffffff; x[d]=rot(x[d]^x[a],16); x[c]=x[c]+x[d]&0xffffffff; x[b]=rot(x[b]^x[c],12); x[a]=x[a]+x[b]&0xffffffff; x[d]=rot(x[d]^x[a],8); x[c]=x[c]+x[d]&0xffffffff; x[b]=rot(x[b]^x[c],7)
    return struct.pack('<16I',*(i+j&0xffffffff for i,j in zip(x,s)))
def stream(key,nonce,d): return b''.join(bytes(i^j for i,j in zip(d[n:n+64],block(key,1+n//64,nonce))) for n in range(0,len(d),64))
def tag(key,nonce,aad,c):
    k=block(key,0,nonce)[:32]; r=int.from_bytes(k[:16],'little')&0x0ffffffc0ffffffc0ffffffc0fffffff; a=0; m=aad+b'\0'*(-len(aad)%16)+c+b'\0'*(-len(c)%16)+struct.pack('<QQ',len(aad),len(c))
    for i in range(0,len(m),16): a=(a+int.from_bytes(m[i:i+16]+b'\1','little'))*r%(2**130-5)
    return (a+int.from_bytes(k[16:],'little')&2**128-1).to_bytes(16,'little')
def seal(key,n,d,aad=b''): o=struct.pack('<IQ',0,n); c=stream(key,o,d); return c+tag(key,o,aad,c)
def unseal(key,n,d,aad=b''):
    o=struct.pack('<IQ',0,n)
    if len(d)<16 or tag(key,o,aad,d[:-16])!=d[-16:]: return None
    return stream(key,o,d[:-16])
def H(*a): return hashlib.blake2s(b''.join(a)).digest()
def mac(k,d): return hashlib.blake2s(d,key=k,digest_size=16).digest()
def kdf(c,d,n):
    t=hmac.new(c,d,hashlib.blake2s).digest(); o=[]; x=b''
    for i in range(n): x=hmac.new(t,x+bytes([i+1]),hashlib.blake2s).digest(); o.append(x)
    return o
CON=H(b'Noise_IKpsk2_25519_ChaChaPoly_BLAKE2s'); HAS=H(CON,b'WireGuard v1 zx2c4 Jason@zx2c4.com')
class Peer:
    "the other end, over a UDP socket of its own"
    clock=0
    def __init__(s,key,to,psk=b'\0'*32,sock=None): s.k=key; s.p=pub(key); s.to=to; s.psk=psk; s.s=sock; s.me=1; s.n=0
    def hear(s,t=3.0):
        if not select.select([s.s],[],[],t)[0]: return b'',None
        return s.s.recvfrom(4096)
    def first(s,stamp=None,key=None):
        s.me+=1; e=os.urandom(32); E=pub(e); c,h=CON,H(HAS,s.to); c,=kdf(c,E,1); h=H(h,E); c,k=kdf(c,mul(e,s.to),2)
        a=seal(k,0,s.p,h); h=H(h,a); c,k=kdf(c,mul(s.k,s.to),2)
        if stamp is None: Peer.clock=max(Peer.clock+1,time.time_ns()); stamp=struct.pack('>QI',(1<<62)+10+Peer.clock//10**9,Peer.clock%10**9)
        b=seal(k,0,stamp,h); h=H(h,b); m=struct.pack('<II',1,s.me)+E+a+b; s.hs=(e,c,h)
        return m+mac(H(b'mac1----',key or s.to),m)+b'\0'*16
    def second(s,m):
        e,c,h=s.hs; t,you,me=struct.unpack_from('<III',m)
        if t!=2 or len(m)!=92 or me!=s.me or m[60:76]!=mac(H(b'mac1----',s.p),m[:60]): return False
        E=m[12:44]; c,=kdf(c,E,1); h=H(h,E); c,=kdf(c,mul(e,E),1); c,=kdf(c,mul(s.k,E),1); c,t,k=kdf(c,s.psk,3); h=H(h,t)
        if unseal(k,0,m[44:60],h)!=b'': return False
        s.out,s.back=kdf(c,b'',2); s.you=you; s.n=0; return True
    def answer(s,m):
        "to a first message of theirs"
        if len(m)!=148 or m[:4]!=b'\1\0\0\0' or m[116:132]!=mac(H(b'mac1----',s.p),m[:116]): return None
        s.you,=struct.unpack_from('<I',m,4); E=m[8:40]; c,h=CON,H(HAS,s.p); c,=kdf(c,E,1); h=H(h,E); c,k=kdf(c,mul(s.k,E),2); who=unseal(k,0,m[40:88],h); h=H(h,m[40:88]); c,k=kdf(c,mul(s.k,who),2)
        if who!=s.to or unseal(k,0,m[88:116],h) is None: return None
        h=H(h,m[88:116]); s.me+=1; e=os.urandom(32); F_=pub(e); c,=kdf(c,F_,1); h=H(h,F_); c,=kdf(c,mul(e,E),1); c,=kdf(c,mul(e,who),1); c,t,k=kdf(c,s.psk,3); h=H(h,t); r=struct.pack('<III',2,s.me,s.you)+F_+seal(k,0,b'',h)
        s.back,s.out=kdf(c,b'',2); s.n=0; return r+mac(H(b'mac1----',s.to),r)+b'\0'*16
    def pack(s,d,n=None):
        if n is None: n=s.n; s.n+=1
        return struct.pack('<IIQ',4,s.you,n)+seal(s.out,n,d+b'\0'*(-len(d)%16))
    def unpack(s,m):
        if m[:4]!=b'\4\0\0\0' or struct.unpack_from('<I',m,4)[0]!=s.me: return None
        return unseal(s.back,struct.unpack_from('<Q',m,8)[0],m[16:])
def add(b):
    b=b+b'\0'*(len(b)%2); t=sum(struct.unpack('!%dH'%(len(b)//2),b))
    while t>>16: t=(t&65535)+(t>>16)
    return ~t&65535
def udp(a,b,p,q,d):
    A_,B_=socket.inet_aton(a),socket.inet_aton(b); u=struct.pack('!HHHH',p,q,8+len(d),0)+d; u=u[:6]+struct.pack('!H',add(A_+B_+struct.pack('!HH',17,len(u))+u) or 65535)+u[8:]
    h=struct.pack('!BBHHHBBH4s4s',69,0,20+len(u),7,0,64,17,0,A_,B_); return h[:10]+struct.pack('!H',add(h))+h[12:]+u

# ---- what the family and the device look like
F=family(); say('family',F[1:])
ka,kb,kp,kx=(hashlib.sha256(x).digest() for x in (b'a',b'b',b'p',b'x')); psk=hashlib.sha256(b'psk').digest()
inside(A); link('veth0','veth',at(1,struct.pack('BxHiII',0,0,0,0,0)+at(3,'veth0')+at(28,B))); ip('veth0','10.0.0.1',24); ip('veth0','fd00::1',64); switch('veth0'); switch('lo')
inside(B); ip('veth0','10.0.0.2',24); ip('veth0','fd00::2',64); switch('veth0'); switch('lo')
for i in range(50): # an IPv6 address is not used before it was asked whether another has it
    try: s=socket.socket(10,2); s.bind(('fd00::2',0)); s.close(); break
    except OSError: time.sleep(.1)
for n,k,o,me in ((A,ka,kb,1),(B,kb,ka,2)):
    inside(n); link('wg0','wireguard'); say('new',about('wg0')); ip('wg0','10.9.0.%d'%me,24); ip('wg0','fd09::%d'%me,64)
    wset('wg0',k,5000+me,peer(pub(o),('10.9.0.%d/32'%(3-me),'fd09::%d/128'%(3-me)),psk,('10.0.0.%d'%(3-me),5000+3-me)))
d=wget('wg0'); q=d['peers'][pub(ka)]; say('shown',d[2],d[3]==bytes([kb[0]&248])+kb[1:31]+bytes([kb[31]&127|64]),d[4]==pub(kb),struct.unpack('H',d[6]),q[2]==psk,q[4]==end('10.0.0.1',5001),q['ips'],[q[k].hex() for k in (5,6,7,8,10)])
say('errors',tr(wset,'none'),tr(wset,'lo'),tr(wset,'veth0'),tr(wset,None),tr(wset,'wg0',raw=at(1,index('wg0'))),tr(wset,'wg0',kb[:31]),tr(wset,'wg0',peers=at(0x8000,b'')),tr(wset,'wg0',peers=peer(pub(kx),('1.2.3.4/33',))),tr(wset,'wg0',flags=2),tr(wset,'wg0',peers=peer(pub(kx),flags=8)),tr(wget,'none'),tr(wget,'lo'),pub(kx) in wget('wg0')['peers'])
if not os.fork(): os.setuid(1000); say('somebody else',tr(wget,'wg0'),tr(wset,'wg0',kx)); os._exit(0)
os.wait(); wset('wg0',peers=peer(pub(kx),flags=1)+peer(pub(kp),flags=4)+peer(pub(kb))); say('not made',len(wget('wg0')['peers']))
wset('wg0',peers=peer(pub(kx),('10.9.0.1/32','10.0.0.0/8','fd09::/16'))); say('taken over',[x['ips'] for x in wget('wg0')['peers'].values()]); wset('wg0',peers=peer(pub(kx),flags=1)+peer(pub(ka),('10.9.0.1/32',)))
say('mac',tr(ask,0,16,5,struct.pack('BxHiII',0,0,index('wg0'),0,0)+at(1,b'\2\0\0\0\0\1')),tr(link,'wg0','wireguard'))
switch('wg0'); inside(A); switch('wg0'); say('up',about('wg0'))

# ---- through both
def sock(n,fam,typ,a,l=0):
    inside(n); s=socket.socket(fam,typ); s.setsockopt(1,2,1); s.bind(a); s.settimeout(20)
    if l: s.listen(l)
    return s
def dial(n,fam,to): inside(n); s=socket.socket(fam,1); s.settimeout(20); s.connect(to); return s
for fam,x in ((2,'10.9.0.%d'),(10,'fd09::%d')):
    a=sock(A,fam,2,(x%1,77)); b=sock(B,fam,2,(x%2,78)); r=[]
    for n in (1,1000,1372,4000): m=os.urandom(n); a.sendto(m,(x%2,78)); g,f=b.recvfrom(9999); b.sendto(g[::-1],f); r.append((g==m,f[:2],a.recv(9999)==m[::-1]))
    say('udp',r); a.close(); b.close()
    l=sock(B,fam,1,('' if fam==2 else '::',80),5); c=dial(A,fam,(x%2,80)); s,f=l.accept(); say('tcp',f[0],s.getsockname()[:2],c.getpeername()[:2],c.getsockname()[0]); m=os.urandom(1<<20)*2
    def give(): c.sendall(m); c.shutdown(1)
    t=threading.Thread(target=give); t.start(); h=hashlib.sha256()
    while True:
        g=s.recv(65536)
        if not g: break
        h.update(g)
    t.join(); s.sendall(h.digest()); s.close(); say('2 MB',c.recv(32,256)==hashlib.sha256(m).digest(),c.recv(1)); c.close(); l.close(); inside(A); s=socket.socket(fam,1); s.settimeout(9); say('nobody listens',tr(s.connect,(x%2,81)))
inside(A); a=seen('wg0',pub(kb)); inside(B); b=seen('wg0',pub(ka)); say('counted',a==b[::-1],a[0]>20000,a[1]>4<<20); q=wget('wg0')['peers'][pub(ka)]; say('handshake now',abs(struct.unpack('qq',q[6])[0]-time.time())<60)
inside(A); s=socket.socket(2,2); say('nobody has it',tr(s.sendto,b'x',('10.9.0.9',9))); wset('wg0',peers=peer(pub(kx),('10.9.0.9/32',))); say('nobody knows where',tr(s.sendto,b'x',('10.9.0.9',9))); wset('wg0',peers=peer(pub(kx),flags=1))

for n,k,x,me in ((A,ka,kb,1),(B,kb,ka,2)): inside(n); wset('wg0',peers=peer(pub(x),to=('fd00::%d'%(3-me),5000+3-me)))
a=sock(A,2,2,('10.9.0.1',77)); b=sock(B,2,2,('10.9.0.2',78)); m=os.urandom(3000); a.sendto(m,('10.9.0.2',78)); g,f=b.recvfrom(9999); b.sendto(g[::-1],f); say('by IPv6',a.recv(9999)==m[::-1],[(inside(n),wget('wg0')['peers'][pub(k)][4]==end('fd00::%d'%o,5000+o))[1] for n,k,o in ((A,kb,2),(B,ka,1))]); a.close(); b.close()

# somebody beside the tunnel says that he is who is behind it: the answer goes through the tunnel, so he never gets a connection
l=sock(A,2,1,('',80),5); l.settimeout(.5); inside(B); s=socket.socket(2,1); s.settimeout(1); s.bind(('10.9.0.2',0)); say('not by the tunnel',tr(s.connect,('10.0.0.1',80)),tr(l.accept)); s.close(); s=socket.socket(2,1); s.settimeout(9); say('as himself',tr(s.connect,('10.0.0.1',80)),tr(l.accept)[1][0]); s.close(); l.close()

# ---- against the peer written here: it sits in B, at a port of its own
inside(B); u=socket.socket(2,2); u.bind(('10.0.0.2',6000)); p=Peer(kp,pub(ka),sock=u); inside(A); wset('wg0',peers=peer(pub(kp),('10.7.0.0/24',))); way('wg0','10.7.0.0',24); s=sock(A,2,2,('10.9.0.1',99)); s.settimeout(.4)
def got(m,to=5001):
    "whether what is inside reaches the program"
    u.sendto(m,('10.0.0.1',to)); return tr(s.recvfrom,99)
G=lambda d,src='10.7.0.1': udp(src,'10.9.0.1',1,99,d)
def shake(m,t=1.0):
    "what it answers to that, but not a packet that only says it lives"
    u.sendto(m,('10.0.0.1',5001))
    while True:
        r=p.hear(t)[0]
        if r[:1]!=b'\4': return r
old=p.first(); r=shake(old); say('answered',len(r),p.second(r)); say('sent',got(p.pack(G(b'one')))); say('back',s.sendto(b'reply',('10.7.0.1',1)),(lambda m:(p.unpack(m[0])[28:33],len(m[0]),m[1]))(p.hear()))
m=p.pack(G(b'two')); say('two',got(m),'again',got(m),got(m)); n=seen('wg0',pub(kp)); got(m); say('not counted',seen('wg0',pub(kp))==n)
a,b,c=(p.pack(G(x)) for x in (b'x',b'y',b'z')); say('out of order',got(c),got(a),got(b),got(a),got(c))
m=p.pack(G(b'far'),5000); say('far ahead',got(m),got(m),got(p.pack(G(b'just'),4000)),got(p.pack(G(b'just'),4000)),got(p.pack(G(b'far'),25000)),got(p.pack(G(b'old'),5001))); p.n=25001 # how far back it looks is its own affair: 1000 is within everybody's reach, 20000 is not
for w,i,bit in (('counter',8,1),('inside',30,1),('tag',-1,128),('whose',4,1),('kind',0,1)): m=bytearray(p.pack(G(b'bad'))); m[i]^=bit; say('one bit of the',w,got(bytes(m)))
say('cut',got(p.pack(G(b'cut'))[:-1]),got(b'\4\0\0\0'),got(b''),got(p.pack(b'')),got(p.pack(b'\x45')),got(p.pack(G(b'long')[:25])))
say('from elsewhere',got(p.pack(G(b'src','10.9.0.2'))),got(p.pack(G(b'src','10.8.0.1'))),'and then',got(p.pack(G(b'good'))))
q=Peer(kp,pub(ka),sock=u); q.you=p.you; q.out=hashlib.sha256(b'no').digest(); say('other keys',got(q.pack(G(b'no'),9000)))
say('first message again',len(shake(old))); say('an older time',len(shake(p.first(struct.pack('>QI',(1<<62)+10,0))))); x=Peer(kx,pub(ka),sock=u); say('a stranger',len(shake(x.first()))); say('wrong sum',len(shake(p.first(key=pub(kb)))))
y=bytearray(p.first()); y[60]^=1; say('one bit of the first',len(shake(bytes(y)))); w=Peer(kp,pub(ka),hashlib.sha256(b'q').digest(),u); r=shake(w.first()); say('other shared key',len(r),w.second(r))
r=shake(p.first()); say('new keys',p.second(r),got(p.pack(G(b'new'))))
inside(B); v=socket.socket(2,2); v.bind(('10.0.0.2',6001)); v.sendto(p.pack(G(b'moved')),('10.0.0.1',5001)); say('roams',tr(s.recvfrom,99)); s.sendto(b'there',('10.7.0.1',1)); p.s=v; say('there now',p.unpack(p.hear()[0])[28:33]); inside(A); say('shown',wget('wg0')['peers'][pub(kp)][4]==end('10.0.0.2',6001))
wset('wg0',peers=peer(pub(kp),flags=1)+peer(pub(kp),('10.7.0.0/24',),to=('10.0.0.2',6000))); p.s=u; Peer.clock+=10**9; s.sendto(b'wait',('10.7.0.1',1)); s.sendto(b'more',('10.7.0.1',1)); r=p.answer(p.hear()[0]); u.sendto(r,('10.0.0.1',5001)); say('it asks',len(r),[p.unpack(p.hear()[0])[28:32] for _ in 'ab'],got(p.pack(G(b'hello'))))
wset('wg0',peers=peer(pub(kp),keep=1)); m=p.hear()[0]; say('kept alive',p.unpack(m),len(m)); wset('wg0',peers=peer(pub(kp),keep=0))

# ---- the port stays where the device was made
say('port taken',tr(lambda:socket.socket(2,2).bind(('0.0.0.0',5001)))); move('wg0',C); say('left',[x for _,x in socket.if_nameindex()]); inside(C); say('there',about('wg0')); ip('wg0','10.9.0.1',24); switch('wg0'); s=sock(C,2,2,('10.9.0.1',99)); b=sock(B,2,2,('10.9.0.2',99)); s.sendto(b'from C',('10.9.0.2',99)); say('from C',b.recvfrom(99)); b.sendto(b'to C',('10.9.0.1',99)); say('to C',s.recvfrom(99))
inside(A); say('still taken',tr(lambda:socket.socket(2,2).bind(('0.0.0.0',5001)))); inside(C); switch('wg0',0); say('off',tr(s.sendto,b'x',('10.9.0.2',99))); gone('wg0'); inside(A); say('free',tr(lambda:socket.socket(2,2).bind(('0.0.0.0',5001))))
