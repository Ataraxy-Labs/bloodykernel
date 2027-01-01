# Who a signal is from: the number of the user that sent it, or of the child that ended or stopped, in every way a program is told
import ctypes, os, signal, struct, select
c = ctypes.CDLL(None, use_errno=True)
def raw(s):
    b = (ctypes.c_ubyte * 128)(); m = struct.pack('Q', 1 << s - 1)
    r = c.syscall(128, m, b, struct.pack('QQ', 5, 0), 8); b = bytes(b) # rt_sigtimedwait
    return r, struct.unpack_from('iii', b, 0)[2], struct.unpack_from('I', b, 20)[0]
S = signal
S.pthread_sigmask(S.SIG_BLOCK, [S.SIGCHLD, S.SIGUSR1, S.SIGUSR2, S.SIGCONT, 40])
S.signal(S.SIGCHLD, lambda *a: None)
def child(uid, f): # back once it is who it is to be
    r, e = os.pipe(); p = os.fork()
    if p == 0:
        if uid: os.setresuid(*uid) if isinstance(uid, tuple) else os.setuid(uid)
        os.write(e, b'x'); f(); os._exit(3)
    os.read(r, 1); os.close(r); os.close(e)
    return p
def waitid(p, o):
    b = (ctypes.c_ubyte * 128)(); r = c.syscall(247, 1, p, b, o, 0); b = bytes(b)
    return r, struct.unpack_from('iii', b, 0)[2], struct.unpack_from('I', b, 20)[0], struct.unpack_from('i', b, 16)[0] == p
for uid in 0, 1234, (1234, 1300, 1400):
    p = child(uid, lambda: None); print(uid, 'ended: told', raw(17), 'waited', waitid(p, 4))
    p = child(uid, signal.pause)
    os.kill(p, 9); print(uid, 'killed: told', raw(17), 'waited', waitid(p, 4))
    p = child(uid, lambda: (os.kill(os.getpid(), 19), signal.pause())); print(uid, 'stopped: told', raw(17), 'waited', waitid(p, 2)); os.kill(p, 18); print(uid, 'goes on: told', raw(17), 'waited', waitid(p, 8)); os.kill(p, 15); print(uid, 'then ends', raw(17), os.waitpid(p, 0)[1])
# a sender that may: same real number
me = os.getpid()
def as_user(uid, f):
    p = os.fork()
    if p == 0:
        os.setresuid(0, 0, 0) if uid == 0 else os.setresuid(uid, 0, 0); f(); os._exit(0)
    os.waitpid(p, 0); raw(17)
for uid in 0, 77:
    as_user(uid, lambda: os.kill(me, 10)); print(uid, 'kill', raw(10))
    as_user(uid, lambda: c.syscall(234, me, me, 10)); print(uid, 'tgkill', raw(10))
    as_user(uid, lambda: c.syscall(424, os.pidfd_open(me), 10, 0, 0)); print(uid, 'pidfd', raw(10))
    i = struct.pack('iiiiiIQ', 40, 0, -1, 0, 5, 4321, 9).ljust(128, b'\0') # says who it is itself
    as_user(uid, lambda: c.syscall(129, me, 40, i)); print(uid, 'rt_sigqueueinfo', raw(40))
    as_user(uid, lambda: c.syscall(297, me, me, 40, i)); print(uid, 'rt_tgsigqueueinfo', raw(40))
    f = c.signalfd(-1, struct.pack('Q', 1 << 9).ljust(128, b'\0'), 0)
    as_user(uid, lambda: os.kill(me, 10)); b = os.read(f, 128); print(uid, 'signalfd', struct.unpack_from('IiiII', b)[0], struct.unpack_from('IiiII', b)[4]); os.close(f)
# in a handler
H = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p); got = []
h = H(lambda s, i, u: got.append((s, struct.unpack('I', ctypes.string_at(i + 20, 4))[0])))
class A(ctypes.Structure): _fields_ = [('h', H), ('m', ctypes.c_ubyte * 128), ('f', ctypes.c_int), ('r', ctypes.c_void_p)]
a = A(h, (ctypes.c_ubyte * 128)(), 4, None); c.sigaction(12, ctypes.byref(a), None); c.sigaction(17, ctypes.byref(a), None)
S.pthread_sigmask(S.SIG_UNBLOCK, [12]); as_user(77, lambda: os.kill(me, 12)); print('handler', got); got.clear()
p = child(1234, lambda: None); S.pthread_sigmask(S.SIG_UNBLOCK, [17]); os.waitpid(p, 0); print('handler', got)
