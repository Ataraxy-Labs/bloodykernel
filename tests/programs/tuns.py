# TUN and TAP: a program that is the other end of a network device
import os,fcntl,struct,socket,select,errno,ctypes,time,signal
L=ctypes.CDLL(None,use_errno=True); os.unshare=getattr(os,'unshare',lambda f:L.unshare(f)); os.unshare(0x40020000)
def wr(p,s):
    try: open(p,'w').write(s); return 'ok'
    except OSError as e: return errno.errorcode[e.errno]
wr('/proc/sys/net/ipv6/conf/default/disable_ipv6','1'); wr('/proc/sys/net/ipv6/conf/all/disable_ipv6','1')
def sh(c): return os.system(c+' >/dev/null 2>&1')
sh('mount --make-rprivate /; mount -t sysfs x /sys')
def io(f,c,a):
    try: r=fcntl.ioctl(f,c,a); return r if isinstance(r,int) else r
    except OSError as e: return errno.errorcode[e.errno]
def tr(f,*a):
    try: return f(*a)
    except OSError as e: return errno.errorcode[e.errno]
SET,GET,FEAT,PERSIST,OWNER,GROUP,LINK=0x400454ca,0x800454d2,0x800454cf,0x400454cb,0x400454cc,0x400454ce,0x400454cd
TUN,TAP,NOPI,ONE,VNET,EXCL,MQ=1,2,0x1000,0x2000,0x4000,0x8000,0x100
def mk(name,fl,flags=os.O_RDWR|os.O_NONBLOCK):
    f=os.open('/dev/net/tun',flags); r=io(f,SET,struct.pack('16sH22x',name,fl)); return f,(r[:16].rstrip(b'\0'),struct.unpack('H',r[16:18])[0]) if isinstance(r,bytes) else r
def sysf(n,k):
    try: return open('/sys/class/net/%s/%s'%(n,k)).read().strip()
    except OSError as e: return errno.errorcode[e.errno]
def say(*a): print(*a,flush=True)
s=os.stat('/dev/net/tun'); say('node',oct(s.st_mode),os.major(s.st_rdev),os.minor(s.st_rdev))
f=os.open('/dev/net/tun',os.O_RDWR); say('features',hex(struct.unpack('I',io(f,FEAT,b'\0'*4))[0]),'without a device',tr(os.read,f,99),tr(os.write,f,b'x'*40),io(f,GET,b'\0'*40),io(f,PERSIST,1),select.select([f],[f],[],0)[:2]==([],[]),[hex(e) for _,e in (lambda p:(p.register(f,31),p.poll(0))[1])(select.poll())]); os.close(f)
say('kinds',[mk(b'',x)[1] for x in (0,TUN|TAP,TUN,TAP,TUN|NOPI,0x800|TUN,TAP|0x4,3)],mk(b'a/b',TUN)[1],mk(b'x%d',TUN)[1],mk(b'x%dy%d',TUN)[1],mk(b'lo',TUN)[1],mk(b'0123456789abcdefg',TUN)[1])
f,r=mk(b'one',TUN|NOPI); say('one',r,mk(b'one',TUN|NOPI)[1],mk(b'one',TAP|NOPI)[1],mk(b'one',TUN|NOPI|EXCL)[1],io(f,SET,struct.pack('16sH22x',b'two',TUN)))
g=io(f,GET,b'\0'*40); say('get',g[:16].rstrip(b'\0'),hex(struct.unpack('H',g[16:18])[0]))
def about(n): return [sysf(n,k) for k in ('type','addr_len','mtu','tx_queue_len','flags','operstate','carrier','tun_flags','owner','group')]
say('about',about('one'),sh('ip addr add 10.9.0.1/24 dev one; ip link set one up'),about('one'))
def rd(f,n=2000,t=1.0):
    if not select.select([f],[],[],t)[0]: return None
    return tr(os.read,f,n)
def ck(b):
    b=b+b'\0'*(len(b)%2); t=sum(struct.unpack('!%dH'%(len(b)//2),b))
    while t>>16: t=(t&65535)+(t>>16)
    return ~t&65535
def ip(a,b,p,d,ttl=64,cut=None):
    h=struct.pack('!BBHHHBBH4s4s',69,0,20+len(d),7,0,ttl,p,0,socket.inet_aton(a),socket.inet_aton(b)); return h[:10]+struct.pack('!H',ck(h))+h[12:]+d
def echo(t,i,n,d=b'data'): h=struct.pack('!BBHHH',t,0,0,i,n)+d; return h[:2]+struct.pack('!H',ck(h))+h[4:]
def pseudo(a,b,p,d): return socket.inet_aton(a)+socket.inet_aton(b)+struct.pack('!BBH',0,p,len(d))
def udp(a,b,x,y,d): h=struct.pack('!HHHH',x,y,8+len(d),0)+d; return h[:6]+struct.pack('!H',ck(pseudo(a,b,17,h)+h))+h[8:]
def show(p):
    if not isinstance(p,bytes): return p
    v,tos,n,_,fl,ttl,pr,c,a,b=struct.unpack('!BBHHHBBH4s4s',p[:20]); d=p[20:]; ok=ck(p[:20])==0
    good=ck(d)==0 if pr==1 else ck(pseudo(socket.inet_ntoa(a),socket.inet_ntoa(b),pr,d)+d)==0
    return hex(v),tos,n,hex(fl),ttl,pr,ok,good,socket.inet_ntoa(a),socket.inet_ntoa(b),(d[:2],d[4:]) if pr==1 else (struct.unpack('!HHH',d[:6]),d[8:])
say('ping in',os.write(f,ip('10.9.0.2','10.9.0.1',1,echo(8,5,1))),show(rd(f)))
u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.bind(('10.9.0.1',5000)); u.settimeout(1)
say('udp in',os.write(f,ip('10.9.0.2','10.9.0.1',17,udp('10.9.0.2','10.9.0.1',77,5000,b'hello'))),u.recvfrom(99),u.sendto(b'back',('10.9.0.2',77)),show(rd(f)))
say('port closed',os.write(f,ip('10.9.0.2','10.9.0.1',17,udp('10.9.0.2','10.9.0.1',77,5001,b'x'))),show(rd(f)))
r=socket.socket(socket.AF_INET,socket.SOCK_RAW,1); r.settimeout(1)
r.sendto(echo(8,9,1),('10.9.0.2',0)); p=rd(f); say('ping out',show(p)); os.write(f,ip('10.9.0.2','10.9.0.1',1,echo(0,9,1))); say(r.recvfrom(99)[0][20:],r.close())
c=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); c.connect(('10.9.0.9',53)); say('connected',c.getsockname()[0],c.send(b'q'),show(rd(f))[8:10]); q=c.getsockname()[1]
b=ip('10.9.0.1','10.9.0.9',17,udp('10.9.0.1','10.9.0.9',q,53,b'q')); os.write(f,ip('10.9.0.9','10.9.0.1',1,echo(3,0,0,b)[:1]+b'\3'+struct.pack('!H',(ck(b'\3\3\0\0\0\0\0\0'+b)))+b'\0\0\0\0'+b)); time.sleep(.05); say('told that nobody is there',tr(c.recv,9,socket.MSG_DONTWAIT))
say('wrong',[tr(os.write,f,x) for x in (b'',b'\x45',b'\x25'*30,b'\x00'*40,ip('10.9.0.2','10.9.0.1',1,echo(8,5,1))[:19])],rd(f,2000,.1))
for i in range(3): u.sendto(b'%d'%i*20,('10.9.0.2',77))
say('short read',len(rd(f,30)),len(rd(f,2000)),select.select([f],[f],[],0)==([f],[f],[]),len(rd(f,0) or b''),show(rd(f,2000,.1)))
say('off',sh('ip link set one down'),tr(os.write,f,ip('10.9.0.2','10.9.0.1',1,echo(8,5,1))),tr(u.sendto,b'x',('10.9.0.2',77)),sh('ip link set one up'))
say('queue',sh('ip link set one txqueuelen 5'),[tr(u.sendto,b'x',('10.9.0.2',77)) for _ in range(9)]); n=0
while rd(f,2000,.1): n+=1
say('kept',n)
os.close(f); say('gone',sysf('one','type'),tr(u.sendto,b'x',('10.9.0.2',77)))
f,r=mk(b'pi',TUN); sh('ip addr add 10.8.0.1/24 dev pi; ip link set pi up'); u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.sendto(b'x',('10.8.0.2',9)); p=rd(f); say('with a head',p[:4],show(p[4:])[8:10],os.write(f,b'\0\0\x08\0'+ip('10.8.0.2','10.8.0.1',1,echo(8,1,1))),rd(f)[:4],tr(os.write,f,b'\0\0\x08'))
u.sendto(b'y'*50,('10.8.0.2',9)); say('cut',rd(f,40)[:4]); os.close(f)
f,r=mk(b'keep',TAP|NOPI); say('kept on',io(f,PERSIST,1),io(f,OWNER,1000),io(f,GROUP,5),about('keep')); os.close(f); say(sysf('keep','type'),sysf('keep','carrier'),mk(b'keep',TUN)[1])
k=os.fork()
if k==0: os.setgroups([]); os.setgid(1000); os.setuid(1000); say('a user',mk(b'keep',TAP|NOPI)[1],mk(b'mine',TAP)[1]); os._exit(0)
os.waitpid(k,0)
k=os.fork()
if k==0: os.setgroups([5]); os.setgid(1000); os.setuid(1000); say('its owner',mk(b'keep',TAP|NOPI)[1]); os._exit(0)
os.waitpid(k,0); f,r=mk(b'keep',TAP|NOPI); say(io(f,PERSIST,0)); os.close(f); say(sysf('keep','type'))
# TAP: whole frames, and who has which address
f,r=mk(b'tap',TAP|NOPI); sh('ip link set tap address 02:00:00:00:00:01; ip addr add 10.7.0.1/24 dev tap; ip link set tap up'); say('tap',r,about('tap')[:3])
u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.bind(('10.7.0.1',600)); u.settimeout(1); u.sendto(b'first',('10.7.0.2',9)); a=rd(f); say('who has',a); M=b'\2\0\0\0\0\2'; me=b'\2\0\0\0\0\1'
os.write(f,me+M+b'\x08\x06'+struct.pack('!HHBBH6s4s6s4s',1,0x800,6,4,2,M,socket.inet_aton('10.7.0.2'),me,socket.inet_aton('10.7.0.1'))); p=rd(f); say('then',p[:14],show(p[14:])[8:]); u.sendto(b'next',('10.7.0.2',9)); say(rd(f)[42:])
os.write(f,b'\xff'*6+M+b'\x08\x06'+struct.pack('!HHBBH6s4s6s4s',1,0x800,6,4,1,M,socket.inet_aton('10.7.0.2'),b'\0'*6,socket.inet_aton('10.7.0.1'))); say('asked',rd(f)); os.write(f,b'\xff'*6+M+b'\x08\x06'+struct.pack('!HHBBH6s4s6s4s',1,0x800,6,4,1,M,socket.inet_aton('10.7.0.2'),b'\0'*6,socket.inet_aton('10.7.0.7'))); say('not mine',rd(f,99,.1))
os.write(f,me+M+b'\x08\0'+ip('10.7.0.2','10.7.0.1',1,echo(8,3,1))); p=rd(f); say('ping',p[:14],show(p[14:])[5:]); say('neighbours',[x.split()[:4]+x.split()[5:] for x in open('/proc/net/arp').read().split('\n')[1:] if x]); say('short',tr(os.write,f,b'x'*13)); os.close(f)
# ifconfig's way, large ones in pieces, two readers, a bridge with a TAP in it, and through another network
f,r=mk(b'old',TUN|NOPI); say('ifconfig',[sh('ifconfig old '+x) for x in ('192.168.9.1 netmask 255.255.255.0 up','mtu 600','txqueuelen 7')],sh('ip addr show dev old | grep -q "192.168.9.1/24"')); u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.sendto(bytes(range(200))*6,('192.168.9.2',9)); ps=[rd(f) for _ in range(3)]; say('pieces',[(len(p),struct.unpack('!H',p[6:8])[0],ck(p[:20])==0) for p in ps],len({p[4:6] for p in ps}),b''.join(p[20:] for p in ps)[8:]==bytes(range(200))*6)
s=[tr(u.sendto,b'x',('192.168.9.2',9)) for _ in range(20)]; n=0
while rd(f,2000,.1): n+=1
say('full',s,n<20); os.close(f)
f,r=mk(b'mq',TUN|NOPI|MQ); g,r2=mk(b'mq',TUN|NOPI|MQ); say('two',r,r2,mk(b'mq',TUN|NOPI)[1]); os.close(g); say(sysf('mq','tun_flags')); os.close(f)
f,r=mk(b'vm',TAP|NOPI|VNET); say('bridge',sh('ip link add br0 type bridge; ip link set br0 address 02:00:00:00:00:09; ip addr add 10.6.0.1/24 dev br0; ip link set vm up; ip link set vm master br0; ip link set br0 up')); time.sleep(.2); br=b'\2\0\0\0\0\x09'
H=b'\0'*10; os.write(f,H+b'\xff'*6+M+b'\x08\x06'+struct.pack('!HHBBH6s4s6s4s',1,0x800,6,4,1,M,socket.inet_aton('10.6.0.2'),b'\0'*6,socket.inet_aton('10.6.0.1')))
def fr(want,t=1.5):
    e=time.time()+t
    while time.time()<e:
        p=rd(f,3000,.3)
        if isinstance(p,bytes) and p[22:24]==want: return p
say('asked',fr(b'\x08\x06')); h=struct.pack('!HHHH',70,71,13,0)+b'hello'; part=(~ck(pseudo('10.6.0.2','10.6.0.1',17,h)))&65535; h=h[:6]+struct.pack('!H',part)+h[8:]
u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.bind(('0.0.0.0',71)); u.settimeout(1); say('left to sum',os.write(f,struct.pack('<BBHHHH',1,0,0,0,34,6)+br+M+b'\x08\0'+ip('10.6.0.2','10.6.0.1',17,h)),u.recvfrom(99),u.sendto(b'answer',('10.6.0.2',70))); p=fr(b'\x08\0'); say(p[10:24],show(p[24:])[8:]); os.close(f)
