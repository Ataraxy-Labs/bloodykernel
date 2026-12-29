# Raw and ping sockets: whole packets in and out, echoes, filters, what may be asked and by whom.
import functools; print=functools.partial(print,flush=True)
import socket,struct,os,ctypes,errno,fcntl
L='127.0.0.1'
def t(f):
    try: r=f(); return r if isinstance(r,(int,bytes,str,tuple,list)) else 'ok'
    except OSError as e: return errno.errorcode[e.errno]
def ck(b):
    if len(b)%2: b+=b'\0'
    s=sum(struct.unpack('!%dH'%(len(b)//2),b)); s=(s>>16)+(s&65535); s+=s>>16; return ~s&65535
def echo(id_,seq,d=b'hello',ty=8,co=0):
    h=struct.pack('!BBHHH',ty,co,0,id_,seq); return struct.pack('!BBHHH',ty,co,ck(h+d),id_,seq)+d
def rx(s):
    s.settimeout(.3)
    try: return s.recvfrom(4096)
    except TimeoutError: return None
    except OSError as e: return errno.errorcode[e.errno]
def ip(p): return (p[0][0],p[0][8],p[0][9],struct.unpack('!H',p[0][2:4])[0],ck(p[0][:20]),socket.inet_ntoa(p[0][12:16]),socket.inet_ntoa(p[0][16:20]),p[0][20:22],p[0][24:],p[1]) if p and not isinstance(p,str) else p
S=socket.socket
print('made',[t(lambda:S(2,3,p)) for p in (0,1,6,17,200,255,256,300)],[t(lambda:S(10,3,p)) for p in (0,58)],t(lambda:S(2,2,1)),t(lambda:S(2,2,58)),t(lambda:S(2,1,1)),t(lambda:S(10,2,58)))
r=S(2,3,1); print('names',r.getsockname(),r.getsockopt(1,3),r.getsockopt(1,38))
print('sent',r.sendto(echo(77,1),(L,0))); print(ip(rx(r))); print(ip(rx(r))); print(rx(r))
print('bad sum',r.sendto(b'\x08\0\0\0\0\1\0\1xx',(L,0)),ip(rx(r)),rx(r))
print('no place',t(lambda:r.send(b'x'*8)),t(lambda:r.sendto(b'x'*66000,(L,0))),t(lambda:r.sendto(b'x',('8.8.8.8',0))) if 0 else '')
r.setsockopt(255,1,struct.pack('I',1<<8)); r.sendto(echo(78,1),(L,0)); print('sieve',ip(rx(r)),rx(r),r.getsockopt(255,1,4)); r.setsockopt(255,1,struct.pack('I',0))
r.setsockopt(0,2,9); r.setsockopt(0,1,16); r.sendto(echo(79,1),(L,0)); p=rx(r); print('ttl, tos',p[0][8],p[0][1]); p=rx(r); print(p[0][8],p[0][1])
h=S(2,3,255); print('own head',h.getsockopt(0,3),t(lambda:h.sendto(b'x'*19,(L,0))))
e=echo(80,2,b'mine'); q=struct.pack('!BBHHHBBH4s4s',0x45,0,0,0,0,33,1,0,bytes(4),socket.inet_aton(L)); print(h.sendto(q+e,(L,0)),ip(rx(r)),ip(rx(r)),rx(h))
c=S(2,3,1); c.connect((L,5)); print('joined',c.getpeername(),c.getsockname(),c.send(echo(81,1)),ip(rx(c)),ip(rx(c))); rx(r); rx(r)
d=S(2,3,1); print('bound',t(lambda:d.bind(('127.0.0.2',0))),d.getsockname()); r.sendto(echo(82,1),(L,0)); print(rx(d)); r.sendto(echo(82,2),('127.0.0.2',0)); print(ip(rx(d)))
while rx(r): pass
o=S(2,3,200); o2=S(2,3,200); print('any number',o.sendto(b'abc',(L,0)),rx(o)[0][20:],rx(o2)[0][20:],rx(r)); x=S(2,3,201); x.close()
u=S(2,2); u.connect((L,9)); u.send(b'none'); p=rx(r); print('nobody there',p[0][9],p[0][20:22],p[0][48:52].hex() if 0 else p[0][-4:],t(lambda:u.send(b'x')))
v=S(2,2); v.bind((L,0)); y=S(2,3,17); y.sendto(struct.pack('!HHHH',5000,v.getsockname()[1],10,0)+b'hi',(L,0)); print('by hand',rx(v),rx(y)[0][28:])
g=S(2,2,1); print('ping',g.getsockname(),t(lambda:g.sendto(b'x'*7,(L,0))),t(lambda:g.sendto(echo(1,1,ty=0),(L,0))),t(lambda:g.sendto(echo(1,1,co=1),(L,0))),g.sendto(echo(1,5),(L,0)))
p=rx(g); print(p[0][:2],struct.unpack('!H',p[0][4:6])[0]==g.getsockname()[1],p[0][6:],ck(p[0]),p[1],rx(g))
k=S(2,2,1); print('its number',t(lambda:k.bind((L,4321))),k.getsockname(),t(lambda:S(2,2,1).bind((L,4321))),k.sendto(echo(9,9),(L,0))); p=rx(k); print(p[0][4:6]==struct.pack('!H',4321)); f=S(2,2); print(t(lambda:f.bind((L,4321))))
try:
    s6=S(10,3,58); print('six',s6.sendto(echo(7,1,ty=128),('::1',0))); a=rx(s6); b=rx(s6); print(a[0][:2],a[0][4:],b[0][:2],b[0][4:],b[1][:2],b[0][2:4]!=b'\0\0')
    g6=S(10,2,58); print(g6.sendto(echo(7,3,ty=128),('::1',0)),rx(g6)[0][6:])
except OSError as e: print('six',e)
if os.fork()==0:
    os.setgid(1000); os.setuid(1000); print('a user',t(lambda:S(2,3,1)),t(lambda:S(2,2,1))); os._exit(0)
os.wait()
if os.fork()==0:
    os.unshare(0x40000000); print('new network',t(lambda:S(2,2,1)),open('/proc/sys/net/ipv4/ping_group_range').read().split()); n=S(2,3,1); print(t(lambda:n.sendto(echo(1,1),(L,0)))); q=S(2,2); fcntl.ioctl(q,0x8914,struct.pack('16sH14x',b'lo',1)); print(n.sendto(echo(1,1),(L,0)),ip(rx(n)) is not None); os._exit(0)
os.wait()
def sh(c): return os.system(c+' >/dev/null 2>&1')
s6=S(10,3,58); s6.setsockopt(41,51,1); s6.sendto(echo(7,1,ty=128),('::1',0)); s6.settimeout(1); print('hops',[(a,b,c[:4]) for a,b,c in s6.recvmsg(99,99)[1]])
# two networks with a pair between them, and a third behind the second
import time
a,b=os.pipe(); c,d=os.pipe()
kid=os.fork()
if kid==0:
    os.unshare(0x40000000); os.write(b,b'x'); os.read(c,1); r=sh('ip link set lo up && ip addr add 10.77.0.2/24 dev q1 && ip link set q1 up'); print('its side',r); os.write(b,b'y'); os.read(c,1)
    n=S(2,3,1); os.write(b,b'z'); os.read(c,1); print('over there',[ip(rx(n)) for _ in range(3)]); os.write(b,b'z'); os.read(c,1); os._exit(0)
def word(): os.write(d,b'x')
os.read(a,1); print('pair',sh('ip link add q0 type veth && ip link set veth0 name q1 && ip link set q1 netns %d && ip addr add 10.77.0.1/24 dev q0 && ip link set q0 up'%kid)); word(); os.read(a,1)
for _ in range(50):
    if sh('ping -c1 -W1 10.77.0.2')==0: break
    time.sleep(.1)
word(); os.read(a,1); r=S(2,3,1); print(r.sendto(echo(5,1),('10.77.0.2',0)),ip(rx(r))); g=S(2,2,1); g.bind(('0.0.0.0',4321)); print(g.sendto(echo(5,2),('10.77.0.2',0)),rx(g)[1]); rx(r)
z=S(2,2); z.sendto(b'gone',('10.77.0.2',7)); p=rx(r); print('closed there',p[0][20:22],p[1],p[0][-4:]); word(); os.read(a,1)
print('command',sh('ping -c1 -W1 10.77.0.2'),sh('ping -c1 -W1 127.0.0.1'),sh('ping -c1 -W1 10.77.0.9')!=0); word(); os.wait()
