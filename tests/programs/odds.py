# Small answers: futexes, timers, waits, signal queues, barriers, the kernel's log, time by kind, sends that wait for more.
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def m86(n):
    if n not in M86: raise SystemExit(f"NO NUMBER {n}")
    return M86[n]
import warnings; warnings.simplefilter('ignore')
import functools; print=functools.partial(print,flush=True)
import ctypes,os,signal,socket,struct,time,threading,resource,fcntl
c=ctypes.CDLL(None,use_errno=True); c.syscall.restype=ctypes.c_long; c.ptrace.restype=ctypes.c_long
def s(*a):
    r=c.syscall(*[ctypes.c_long(x) if isinstance(x,int) else x for x in (m86(a[0]),*a[1:])]); return r if r>=0 else -ctypes.get_errno()
P=ctypes.addressof
b=ctypes.create_string_buffer(4096); w=(ctypes.c_uint32*8)()
print('requeue',[s(98,P(w),4,x,y,P(w)+z,0) for x,y,z in ((1,-1,4),(-1,1,4),(1,1,2),(1,1,4))],s(98,P(w),4,1,1,8,0),s(98,P(w),3,-1,1,P(w)+4,0))
print('waitv',s(449,0,1,0,0,1),s(449,P(b),0,0,0,1),s(449,P(b),1,0,0,9),s(449,P(b),1,0,P(b),9))
print('wait',s(260,-2147483648,0,0,0),s(260,-2147483647,0,0,0))
def core(on):
    p=os.fork()
    if p==0:
        os.chdir('/tmp'); resource.setrlimit(resource.RLIMIT_CORE,(on,on)); os.abort()
    r=os.waitid(os.P_PID,p,os.WEXITED); return r.si_code,r.si_status
print('ended',core(0))
t=ctypes.c_int(); s(107,0,0,P(t))
print('timer',s(108,t.value,0),s(108,99,P(b)),s(110,t.value,0,0,0),s(110,99,0,0,0),s(110,99,0,8,0),s(110,99,0,P(b),0),s(111,t.value))
print('clocks',[s(113,k,P(b)) for k in range(13)])
hit=[]
signal.signal(signal.SIGUSR1,lambda *a:hit.append(1))
ev=struct.pack('qii',5,signal.SIGUSR1,0)+bytes(48); e=ctypes.create_string_buffer(ev); s(107,1,P(e),P(t))
signal.pthread_sigmask(signal.SIG_BLOCK,[signal.SIGUSR1])
struct.pack_into('4q',b,0,0,1,0,1); s(110,t.value,1,P(b),0); time.sleep(.05)
struct.pack_into('4q',b,0,0,0,0,0)
i=signal.sigwaitinfo([signal.SIGUSR1]); o=s(109,t.value); s(110,t.value,0,P(b),0); print('overrun',o==2147483647,i.si_code)
signal.pthread_sigmask(signal.SIG_UNBLOCK,[signal.SIGUSR1])
ready=threading.Event(); go=threading.Event(); ids=[]
def th(): ids.append(threading.get_native_id()); ready.set(); go.wait()
x=threading.Thread(target=th); x.start(); ready.wait()
struct.pack_into('iiiiiiq',b,0,10,0,-1,0,os.getpid(),0,7); hit.clear()
print('thread',s(129,ids[0],0),s(129,ids[0],10),s(138,ids[0],10,P(b)),s(138,999999,10,P(b))); time.sleep(.05); print(len(hit)>0); go.set(); x.join()
if os.fork()==0:
    signal.pthread_sigmask(signal.SIG_BLOCK,[40,41,10]); os.setuid(54321); resource.setrlimit(resource.RLIMIT_SIGPENDING,(2,2)); me=os.getpid()
    print('queue',[s(131,me,me,40) for _ in range(4)],s(129,me,41),s(131,me,me,10),s(138,me,41,P(b)),flush=True); os._exit(0)
os.wait()
print('barrier',s(283,0,0,0),[(k,s(283,k,0,0)) for k in (1,8,16,8,32,64,32,128,256,128,512,1024,3)],[s(283,k,1,0) for k in (0,8,128,256,512)],flush=True)
if os.fork()==0: print('child',s(283,512,0,0),flush=True); os._exit(0)
os.wait()
print('log',s(116,10,0,0),s(116,3,P(b),0),s(116,3,0,5),s(116,3,P(b),-1),s(116,2,0,5),s(116,8,0,0),s(116,8,0,9),s(116,11,0,0),s(116,0,0,0),s(116,1,0,0))
if os.fork()==0: os.setuid(1000); print('log, a user',[s(116,k,P(b),0) for k in (0,2,3,4,8,9)],s(116,10,0,0),flush=True); os._exit(0)
os.wait()
def burn(f,n):
    z=time.process_time()+n
    while time.process_time()<z: f()
os.times(); a=os.times(); burn(lambda:[os.stat('/') for _ in range(2000)],.3); d=os.times()
q=open('/proc/self/stat').read().rsplit(')',1)[1].split(); g=resource.getrusage(0)
print('time',d.system-a.system>=.02,d.user-a.user>.03,int(q[12])>=2,int(q[11])>3,g.ru_stime>.02,abs(g.ru_stime-int(q[12])/100)<.1)
p=os.fork()
if p==0: burn(lambda:[os.stat('/') for _ in range(2000)],.3); os._exit(0)
_,_,g=os.wait4(p,0); print('time of a child',g.ru_stime>.02,os.times().children_system>=.02,g.ru_utime>.03)
l=open('/proc/stat').readline().split(); print('idle',int(l[4])>int(l[1]),float(open('/proc/uptime').read().split()[1])>1)
def rx(k,n=100):
    k.setblocking(False)
    try: return len(k.recv(n))
    except OSError as e: return e.errno
M=socket.MSG_MORE
r=socket.socket(2,2); r.bind(('127.0.0.1',0)); r2=socket.socket(2,2); r2.bind(('127.0.0.1',0)); u=socket.socket(2,2)
print('datagram',u.sendto(b'abc',M,r.getsockname()),rx(r),u.sendto(b'de',M,r2.getsockname()),rx(r),u.sendto(b'f',r2.getsockname()),rx(r),rx(r2))
u.connect(r.getsockname()); u.setsockopt(17,1,1); print('cork',u.send(b'abc'),u.send(b'x'),rx(r),u.setsockopt(17,1,0),rx(r))
try: u.send(b'x'*60000,M); u.send(b'x'*6000)
except OSError as e: print('too long',e.errno)
print(rx(r),u.send(b'ok'),rx(r))
l=socket.socket(); l.bind(('127.0.0.1',0)); l.listen(); k=socket.create_connection(l.getsockname()); a,_=l.accept()
print('stream',k.send(b'abc',M),rx(a),k.send(b'd',M),rx(a),k.send(b'e'),rx(a))
k.setsockopt(6,3,1); print(k.send(b'abc'),rx(a),k.setsockopt(6,3,0),rx(a)); k.send(b'abcd',M); print(rx(a)); a.setblocking(True); z=time.time(); print(len(a.recv(9)),.1<time.time()-z<.6); k.send(b'last',M); k.close(); print(a.recv(9),a.recv(9))
print('no check',u.setsockopt(1,11,1),u.getsockopt(1,11))
n=socket.socket(2,2); f=lambda c_,v=0:struct.unpack('i',fcntl.ioctl(n,c_,struct.pack('16sI12x',b'lo',v))[16:20])[0]
if os.fork()==0:
    os.unshare(0x40000000); n=socket.socket(2,2); print('mtu',f(0x8921)); f(0x8922,1500); print(f(0x8921),open('/sys/class/net/lo/mtu').read() if os.path.exists('/sys/class/net/lo') and 0 else ''); os.setuid(1000)
    try: f(0x8922,1600)
    except OSError as e: print(e.errno,flush=True)
    os._exit(0)
os.wait()
m=os.stat('/dev/userfaultfd'); print('device',oct(m.st_mode),os.major(m.st_rdev),os.minor(m.st_rdev)); d=os.open('/dev/userfaultfd',os.O_RDWR); q=fcntl.ioctl(d,0xaa00,0x80000); print(q>2,fcntl.fcntl(q,1),s(29,d,0xaa01,0),s(29,d,0xaa00,4),s(63,d,P(b),1),s(64,d,P(b),1))
