# packet sockets with the third ring: blocks that fill, blocks that end by time, and what happens when the program is slow
import socket,struct,mmap,select,time,os,errno,subprocess
def sh(c): return subprocess.run(c,shell=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode
def tr(f,*a):
    try: return f(*a)
    except OSError as e: return errno.errorcode[e.errno]
print('net',sh('unshare -n true')); import ctypes; L=ctypes.CDLL(None,use_errno=True); L.unshare(0x40000000); sh('ip link add a0 type veth peer name b0; ip link set a0 address 02:00:00:00:00:01; ip link set veth0 address 02:00:00:00:00:02; ip link set b0 address 02:00:00:00:00:02'); B='b0' if sh('ip link show b0')==0 else 'veth0'
for d in ('lo','a0',B):
    try: open('/proc/sys/net/ipv6/conf/%s/disable_ipv6'%d,'w').write('1')
    except OSError: pass
sh('ip link set a0 arp off; ip link set %s arp off; ip link set a0 up; ip link set %s up'%(B,B)); time.sleep(.1)
P=0x88b5; S=263; VER,HDR,RES,RING,STAT=10,11,12,5,6
def new(kind=socket.SOCK_RAW,v=2):
    s=socket.socket(17,kind,socket.htons(P)); s.bind((B,P)); s.setsockopt(S,VER,v); return s
def ring(s,bs,bn,fs,fn,tov=0,priv=0,feat=0,cut=28): return tr(s.setsockopt,S,RING,struct.pack('7I',bs,bn,fs,fn,tov,priv,feat)[:cut])
s=new(); print('version',s.getsockopt(S,VER),tr(s.setsockopt,S,VER,3),[struct.unpack('I',s.getsockopt(S,HDR,0) or b'\0'*4) if 0 else None])
b=ctypes.c_uint
for v in (0,1,2,3):
    x=b(v); n=b(4); r=L.getsockopt(s.fileno(),S,HDR,ctypes.byref(x),ctypes.byref(n)); print('header',v,r,x.value if r==0 else errno.errorcode[ctypes.get_errno()])
print('stats',struct.unpack('3I',s.getsockopt(S,STAT,12)),len(s.getsockopt(S,STAT,99)),len(s.getsockopt(S,STAT,8)))
for a in [(4096,2,2048,4,0,0,0,16),(4096,2,2048,4,0,0,0,27),(4096,2,64,128),(4096,2,80,102),(4096,2,2048,3),(4096,0,2048,1),(4096,0,0,0),(1000,2,500,4),(4096,2,2048,4,0,0xffffffff),(4096,2,2048,4,0,0x7fffffff),(4096,2,2048,4,0,3980),(4096,2,2048,4,0,3981),(4096,2,2048,4,0,3973),(4096,2,2048,4,0,3976),(4096,2,2048,4,0,3977),(0,2,2048,4),(0x80000000,2,2048,4),(8192,2,8192,2,5,16,1)]:
    s=new(); r=ring(s,*a); print('ring',a,r,tr(s.setsockopt,S,VER,1),tr(s.setsockopt,S,RES,8),ring(s,4096,2,2048,4),ring(s,0,0,0,0),tr(s.setsockopt,S,VER,1)); s.close()
s=new(); s.setsockopt(S,RES,100); print('reserve',ring(s,4096,2,160,50),ring(s,4096,2,176,46)); s.close()
o=socket.socket(17,socket.SOCK_RAW,0); o.bind(('a0',0))
def send(n,c=b'x'): o.send(b'\2\0\0\0\0\2\2\0\0\0\0\1'+struct.pack('!H',P)+c*(n-14))
def desc(m,at):
    ver,pv,st,num,first,ln,seq,fs,fn,ls,ln_=struct.unpack_from('<6IQ4I',m,at); return dict(ver=ver,priv=pv,status=st,num=num,first=first,len=ln,seq=seq),(fs,fn),(ls,ln_)
def pkts(m,at,bs):
    d,f,l=desc(m,at); r=[]; p=at+d['first']
    for i in range(d['num']):
        nx,sec,ns,snap,ln,st,mac,net,h,tci,tpid,pad=struct.unpack_from('<6I2H2I2H',m,p); r.append((nx,snap,ln,st&0x7f,mac,net,tci,tpid,bytes(m[p+40:p+48])==b'\0'*8,(bytes(m[p+48:p+68])[:2]+bytes(m[p+56:p+66])).hex(),bytes(m[p+mac:p+mac+16])[-3:],m[p+mac+snap-1]))
        if i==d['num']-1: r.append(('last',(sec,ns)==l,f<=(sec,ns)))
        p+=nx
    return r
def wait(s,t=1):
    p=select.poll(); p.register(s,select.POLLIN); r=p.poll(int(t*1000)); return [x[1] for x in r]
def free(m,at): m[at+8:at+12]=b'\0'*4
for kind in (socket.SOCK_RAW,socket.SOCK_DGRAM):
    s=new(kind); print('open',ring(s,4096,3,2048,6,60,20)); m=mmap.mmap(s.fileno(),3*4096); print([desc(m,i*4096)[0] for i in range(3)],wait(s,.15))
    t=time.time(); send(60,b'a'); send(77,b'b'); send(14+9,b'c'); print('not yet',desc(m,0)[0]['status'],desc(m,0)[0]['num']); print('by time',wait(s),time.time()-t<.4,desc(m,0)[0]); print(pkts(m,0,4096)); print('next',desc(m,4096)[0],wait(s,.05)); free(m,0); print('given back',wait(s,.05))
    time.sleep(.2); print('empty stays',desc(m,4096)[0]['status'],desc(m,4096)[0]['seq'])
    # full blocks end at once, one after the other; then the queue stands still until a block comes back
    for i in range(16): send(1000,bytes([65+i]))
    time.sleep(.15); print('full',[desc(m,i*4096)[0] for i in range(3)]); print([[(q[0],q[1],q[-1]) for q in pkts(m,i*4096,4096)] for i in (1,2,0)]); print('stats',struct.unpack('3I',s.getsockopt(S,STAT,12)),struct.unpack('3I',s.getsockopt(S,STAT,12)))
    free(m,4096); time.sleep(.15); print('open again',desc(m,4096)[0]); send(500,b'z'); print(wait(s),); time.sleep(.15); print(desc(m,4096)[0]); free(m,8192); free(m,0); time.sleep(.15)
    send(1500,b'l'); time.sleep(.15); print('long',[(desc(m,i*4096)[0]['status'],desc(m,i*4096)[0]['num'],desc(m,i*4096)[0]['seq']) for i in range(3)],pkts(m,8192,4096)); print('busy',ring(s,0,0,0,0),tr(s.setsockopt,S,VER,0)); s.settimeout(.05); print('recv',tr(lambda:s.recv(10)) if 0 else '-'); m.close(); print('gone',ring(s,0,0,0,0),tr(s.setsockopt,S,VER,0)); s.close()
# a frame larger than a block can hold is cut; many small ones; a hash when asked for one
s=new(); print(ring(s,4096,2,2048,4,40,2800)); m=mmap.mmap(s.fileno(),8192); send(1500,b'q'); time.sleep(.12); print('cut',desc(m,0)[0],pkts(m,0,4096)); m.close(); s.close()
s=new(); print(ring(s,65536,2,2048,64,700)); m=mmap.mmap(s.fileno(),131072)
for i in range(700): send(60+i%40,bytes([i%251]))
time.sleep(1); print('many',[desc(m,i*65536)[0] for i in (0,1)],sum(q[1] for i in (0,1) for q in pkts(m,i*65536,65536) if len(q)>3),struct.unpack('3I',s.getsockopt(S,STAT,12))); m.close(); s.close()
