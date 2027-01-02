# who runs first: SCHED_FIFO and SCHED_RR before everybody else, by rank, in turn; nice shares; all on one processor
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def m86(n):
    if n not in M86: raise SystemExit(f"NO NUMBER {n}")
    return M86[n]
import os,time,signal,threading,struct,ctypes,errno,mmap
L=ctypes.CDLL(None,use_errno=True); O,F,R,B,I=os.SCHED_OTHER,os.SCHED_FIFO,os.SCHED_RR,os.SCHED_BATCH,os.SCHED_IDLE
M86 = {63: 0, 64: 1, 57: 3, 80: 5, 62: 8, 222: 9, 226: 10, 215: 11, 214: 12, 134: 13, 135: 14, 139: 15, 29: 16, 67: 17, 68: 18, 65: 19, 66: 20, 124: 24, 216: 25, 227: 26, 232: 27, 233: 28, 194: 29, 196: 30, 195: 31, 23: 32, 101: 35, 102: 36, 103: 38, 172: 39, 71: 40, 198: 41, 203: 42, 202: 43, 206: 44, 207: 45, 211: 46, 212: 47, 210: 48, 200: 49, 201: 50, 204: 51, 205: 52, 199: 53, 208: 54, 209: 55, 220: 56, 221: 59, 93: 60, 260: 61, 129: 62, 160: 63, 190: 64, 193: 65, 191: 66, 197: 67, 186: 68, 189: 69, 188: 70, 187: 71, 25: 72, 32: 73, 82: 74, 83: 75, 45: 76, 46: 77, 17: 79, 49: 80, 50: 81, 52: 91, 55: 93, 166: 95, 169: 96, 163: 97, 165: 98, 179: 99, 153: 100, 117: 101, 174: 102, 116: 103, 176: 104, 146: 105, 144: 106, 175: 107, 177: 108, 154: 109, 173: 110, 157: 112, 145: 113, 143: 114, 158: 115, 159: 116, 147: 117, 148: 118, 149: 119, 150: 120, 155: 121, 151: 122, 152: 123, 156: 124, 90: 125, 91: 126, 136: 127, 137: 128, 138: 129, 133: 130, 132: 131, 92: 135, 43: 137, 44: 138, 141: 140, 140: 141, 118: 142, 121: 143, 119: 144, 120: 145, 125: 146, 126: 147, 127: 148, 228: 149, 229: 150, 230: 151, 231: 152, 58: 153, 41: 155, 167: 157, 171: 159, 164: 160, 51: 161, 81: 162, 89: 163, 170: 164, 40: 165, 39: 166, 224: 167, 225: 168, 142: 169, 161: 170, 162: 171, 105: 175, 106: 176, 60: 179, 42: 180, 178: 186, 213: 187, 5: 188, 6: 189, 7: 190, 8: 191, 9: 192, 10: 193, 11: 194, 12: 195, 13: 196, 14: 197, 15: 198, 16: 199, 130: 200, 98: 202, 122: 203, 123: 204, 0: 206, 1: 207, 4: 208, 2: 209, 3: 210, 18: 212, 234: 216, 61: 217, 96: 218, 128: 219, 192: 220, 223: 221, 107: 222, 110: 223, 108: 224, 109: 225, 111: 226, 112: 227, 113: 228, 114: 229, 115: 230, 94: 231, 21: 233, 131: 234, 235: 237, 237: 238, 236: 239, 180: 240, 181: 241, 182: 242, 183: 243, 184: 244, 185: 245, 104: 246, 95: 247, 217: 248, 218: 249, 219: 250, 30: 251, 31: 252, 27: 254, 28: 255, 238: 256, 56: 257, 34: 258, 33: 259, 54: 260, 79: 262, 35: 263, 38: 264, 37: 265, 36: 266, 78: 267, 53: 268, 48: 269, 72: 270, 73: 271, 97: 272, 99: 273, 100: 274, 76: 275, 77: 276, 84: 277, 75: 278, 239: 279, 88: 280, 22: 281, 85: 283, 47: 285, 86: 286, 87: 287, 242: 288, 74: 289, 19: 290, 20: 291, 24: 292, 59: 293, 26: 294, 69: 295, 70: 296, 240: 297, 241: 298, 243: 299, 262: 300, 263: 301, 261: 302, 264: 303, 265: 304, 266: 305, 267: 306, 269: 307, 268: 308, 168: 309, 270: 310, 271: 311, 272: 312, 273: 313, 274: 314, 275: 315, 276: 316, 277: 317, 278: 318, 279: 319, 294: 320, 280: 321, 281: 322, 282: 323, 283: 324, 284: 325, 285: 326, 286: 327, 287: 328, 288: 329, 289: 330, 290: 331, 291: 332, 292: 333, 293: 334, 424: 424, 425: 425, 426: 426, 427: 427, 428: 428, 429: 429, 430: 430, 431: 431, 432: 432, 433: 433, 434: 434, 435: 435, 436: 436, 437: 437, 438: 438, 439: 439, 440: 440, 441: 441, 442: 442, 443: 443, 444: 444, 445: 445, 446: 446, 447: 447, 448: 448, 449: 449, 450: 450, 451: 451, 452: 452, 453: 453, 454: 454, 455: 455, 456: 456, 457: 457, 458: 458, 459: 459, 460: 460, 461: 461, 462: 462, 463: 463, 464: 464, 465: 465, 466: 466, 467: 467, 468: 468, 469: 469}  # this test names calls by arm64 numbers; the table gives the x86-64 ones
def miss(n): import sys; sys.stderr.write(f"NO NUMBER {n}\n"); return n+100000
def sc(n,*a):
    r=L.syscall(ctypes.c_long(m86(n)),*[ctypes.c_long(x) if isinstance(x,int) else x for x in a])
    if r<0: raise OSError(ctypes.get_errno(),errno.errorcode[ctypes.get_errno()])
    return r
def pol(h,r=0,pid=0): sc(119,pid,h,ctypes.byref(ctypes.c_int(r))) # the C library here refuses to
def how(): return sc(120,0)
def rank(): x=ctypes.c_int(); sc(121,0,ctypes.byref(x)); return x.value
os.sched_setaffinity(0,{0}); m=mmap.mmap(-1,65536); n0=[0]
def now(): return time.monotonic_ns()
P=os.pipe(); os.set_blocking(P[0],False)
def log(c): os.write(P[1],c.encode()) # one call: nobody comes in between
def logged():
    try: return os.read(P[0],999).decode()
    except BlockingIOError: return ''
def burn(ms): e=time.thread_time_ns()+ms*1000000; [0 for _ in iter(lambda:time.thread_time_ns()<e,False)]
def kid(f,h=O,r=0):
    p=os.fork()
    if p==0:
        try:
            if h!=O: pol(h,r)
            f()
        finally: os._exit(0)
    return p
def over(ps): [os.waitpid(p,0) for p in ps]
try: pol(F,50); print('fifo ok',how(),rank())
except OSError as e: print('fifo',e)
# the parent is FIFO 50: children don't start before it sleeps, then in the order of their ranks; same rank: first come, first served, each to its end
def one(c): return lambda:(log(c),burn(4),log(c.lower()))
def start(spec):
    ps=[]
    for c,h,r in spec: ps.append(kid(one(c),F,51)) if 0 else ps.append(gate(c,h,r))
    return ps
def gate(c,h,r):
    # the child is of its rank before anybody but us can run
    p=os.fork()
    if p==0: one(c)(); os._exit(0)
    pol(h,r,p); return p
for i in range(3):
    ps=start([('A',F,10),('B',F,30),('C',F,20),('D',F,30)]); log('-'); over(ps); print('by rank',logged())
ps=start([('A',O,0),('B',F,1),('C',O,0),('D',R,2)]); over(ps); s=logged(); print('before all others',s[:4],sorted(s[4:]))
# a higher one that wakes up runs at once, a lower one waits; seen in pipes and by the clock
def pipewake(h,r):
    a,b=os.pipe(); c,d=os.pipe()
    p=os.fork()
    if p==0: os.write(d,b'r'); os.read(a,1); log('W'); os._exit(0)
    pol(h,r,p); os.read(c,1); time.sleep(.01); log('s'); os.write(b,b'x'); log('t'); burn(2); log('u'); over([p]); [os.close(x) for x in (a,b,c,d)]; return logged()
print('woken',[pipewake(F,60),pipewake(F,50),pipewake(F,40),pipewake(R,51),pipewake(O,0)])
def late(h,r,bh,br,ms=60):
    # how late a sleeper wakes beside one that only computes
    p=gate2(bh,br,ms); pol(h,r); w=[]
    for _ in range(8): t=now(); time.sleep(.003); w.append(now()-t-3000000)
    os.kill(p,9); os.waitpid(p,0); pol(F,50); return sorted(w)[2] # a busy machine makes some late on Linux too
def gate2(h,r,ms):
    p=os.fork()
    if p==0: burn(ms); os._exit(0)
    pol(h,r,p); return p
print('late',late(F,60,F,10)<700000,late(F,60,O,0)<700000,late(R,5,O,0)<700000)
# yielding: to the same rank, never to a lower one; without yielding FIFO stays; RR shares after a tenth of a second
def yielder(c,n): return lambda:[(log(c),os.sched_yield()) for _ in range(n)]
def three(h,f,g,r1=20,r2=20):
    a=os.fork()
    if a==0: f(); os._exit(0)
    pol(h,r1,a); b=os.fork()
    if b==0: g(); os._exit(0)
    pol(h,r2,b); over([a,b]); return logged()
print('yield',three(F,yielder('a',4),yielder('b',4)),three(F,yielder('a',3),yielder('b',3),21,20),three(R,yielder('a',3),yielder('b',3)))
def long(c): return lambda:[(log(c),burn(20)) for _ in range(8)]
s=three(F,long('a'),long('b')); print('fifo long',s); s=three(R,long('a'),long('b')); t=s.replace('ab','a b').replace('ba','b a').split(); print('rr long',len(t)>2,len(t[0])<=6) # a busy machine makes more turns, also Linux
# changing rank while others wait
def change():
    ps=[gate(c,F,r) for c,r in (('A',10),('B',20),('C',30))]; pol(F,40,ps[0]); pol(O,0,ps[2]); over(ps); return logged()
time.sleep(1.1); print('changed',change()) # after a second of work by ranks an ordinary one is due for its share, on Linux too: rest first
def lower():
    p=gate('A',F,40); log('1'); pol(F,30); log('2'); pol(F,50); over([p]); return logged()
print('lowered',lower())
# locks: who waits with the higher rank gets it first
def asleep(p):
    n=0
    while n<3: time.sleep(.004); n=n+1 if open('/proc/%d/stat'%p).read().rsplit(')',1)[1].split()[0]=='S' else 0
def locks():
    f=ctypes.c_uint32.from_buffer(m,40960); f.value=1; ps=[]
    for c,h,r in (('a',O,0),('b',F,11),('c',F,33),('d',O,0),('e',F,22),('f',F,33)):
        p=os.fork()
        if p==0: L.syscall(ctypes.c_long(202),ctypes.byref(f),0,1,None,None,0); log(c); os._exit(0)
        pol(h,r,p); asleep(p); ps.append(p)
    for _ in range(6): L.syscall(ctypes.c_long(202),ctypes.byref(f),1,1,None,None,0)
    over(ps); return logged()
time.sleep(1.1); o=locks(); print('futex',o[:4]+''.join(sorted(o[4:])))
# children take it over, or not when told so
def heir():
    pol(F|0x40000000,45); p=os.fork()
    if p==0: log('o' if how()==O else 'x'); os._exit(0)
    over([p]); pol(F,50); p=os.fork()
    if p==0: log('f' if how()==F else 'x'); os._exit(0)
    over([p]); return logged()
print('children',heir())
# everybody else still gets a twentieth when one of rank never stops
def rest():
    e=now()+1200000000; a=os.fork()
    if a==0:
        while now()<e: pass
        os._exit(0)
    pol(F,20,a); b=os.fork()
    if b==0:
        pol(O,0) if 0 else None; c=time.thread_time_ns()
        while now()<e-50000000: pass
        struct.pack_into('q',m,50000,time.thread_time_ns()-c); os._exit(0)
    pol(O,0,b); over([a,b]); return struct.unpack_from('q',m,50000)[0]/1e6
r=rest(); print("rest",15<r<150)
# shares by nice
def share(*kinds):
    e=now()+600000000; ps=[]
    for i,(h,ni) in enumerate(kinds):
        p=os.fork()
        if p==0:
            pol(h,0); os.setpriority(0,0,ni); time.sleep(.02); c=time.thread_time_ns()
            while now()<e: pass
            struct.pack_into('q',m,50000+8*i,time.thread_time_ns()-c); os._exit(0)
        ps.append(p)
    over(ps); v=[struct.unpack_from('q',m,50000+8*i)[0] for i in range(len(kinds))]; return [round(100*x/sum(v)) for x in v]
q=[share((O,0),(O,5)),share((O,0),(O,19)),share((O,0),(I,0)),share((O,-10),(O,0)),share((O,0),(O,0),(O,3)),share((B,0),(O,0))]
print('shares',[all(abs(x-y)<=5 for x,y in zip(a,b)) for a,b in zip(q,([75,25],[99,1],[100,0],[90,10],[40,40,20],[50,50]))])
import sys; print(r,q,file=sys.stderr) if len(sys.argv)>1 else None
