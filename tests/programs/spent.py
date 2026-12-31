# which thread gets the signal of a timer that counts processor time: the one that uses it. Prints the same on Linux and on Bloody Kernel.
import ctypes, mmap, os, resource, signal, struct, threading, time
L = ctypes.CDLL(None, use_errno=True)
# two pieces of machine code, for Python's own handlers always run in the first thread. A handler that writes down who runs it, and a loop that ends when a word is set
page = mmap.mmap(-1, 65536, prot=7); at = ctypes.addressof(ctypes.c_char.from_buffer(page)); NOTES = at + 4096; STOP = at + 2048; MOST = 8000
page[0:42] = b'\xb8\xba\0\0\0\x0f\x05\x48\xba' + struct.pack('Q', NOTES) + b'\xb9\1\0\0\0\xf0\x48\x0f\xc1\x0a\x48\x81\xf9' + struct.pack('I', MOST) + b'\x73\x04\x89\x44\x8a\x08\xc3' + b'\x90'
page[512:519] = b'\x8b\x07\x85\xc0\x74\xfa\xc3'
spin = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(at + 512)
class act(ctypes.Structure): _fields_ = [('handler', ctypes.c_void_p), ('mask', ctypes.c_ulong * 16), ('flags', ctypes.c_int), ('restorer', ctypes.c_void_p)]
def handle(sig): a = act(at, flags=0x10000000); assert L.sigaction(sig, ctypes.byref(a), None) == 0
def notes(): n = struct.unpack_from('Q', page, 4096)[0]; return list(struct.unpack_from(f'{min(n, MOST)}I', page, 4104))
def run(name, sig, start, stop, threads=1, blocked=False, want=40):
    "the first thread sleeps while others work; who got the signals?"
    page[4096:4104] = bytes(8); page[2048:2052] = bytes(4); ids = []
    def work():
        signal.pthread_sigmask(signal.SIG_BLOCK if blocked else signal.SIG_UNBLOCK, [sig]); ids.append(threading.get_native_id()); spin(STOP)
    l = [threading.Thread(target=work) for i in range(threads)]
    for t in l: t.start()
    while len(ids) < threads: time.sleep(.01)
    start(); end = time.time() + 60
    while len(notes()) < want and time.time() < end: time.sleep(.1)
    stop(); page[2048:2052] = b'\1\0\0\0'
    for t in l: t.join()
    n = notes(); me = threading.get_native_id(); all_ = max(len(n), 1)
    # one or two may meet the first thread in the moment it looks
    print(name, len(n) >= want, 'workers', 'nearly all' if sum(x in ids for x in n) >= all_ * .8 else 'none' if not set(n) & set(ids) else 'some', 'first', 'nearly all' if n.count(me) >= all_ * .8 else 'few', 'everyone' if all(n.count(i) for i in ids) else 'not everyone', flush=True)
def clock(which): return lambda: signal.setitimer(which, .01, .01), lambda: signal.setitimer(which, 0)
def posix(sig):
    class ev(ctypes.Structure): _fields_ = [('value', ctypes.c_long), ('sig', ctypes.c_int), ('how', ctypes.c_int), ('pad', ctypes.c_int * 12)]
    e = ev(0, sig, 0); t = ctypes.c_int(); assert L.syscall(222, 2, ctypes.byref(e), ctypes.byref(t)) == 0
    return lambda: L.syscall(223, t.value, 0, struct.pack('4Q', 0, 10**7, 0, 10**7), None), lambda: L.syscall(226, t.value)
for s in (signal.SIGPROF, signal.SIGVTALRM, signal.SIGUSR1, signal.SIGXCPU): handle(s)
run('all time', signal.SIGPROF, *clock(signal.ITIMER_PROF))
run('time in programs', signal.SIGVTALRM, *clock(signal.ITIMER_VIRTUAL))
run('a timer', signal.SIGUSR1, *posix(signal.SIGUSR1))
run('two at work', signal.SIGPROF, *clock(signal.ITIMER_PROF), threads=2, want=80)
run('who works blocks it', signal.SIGPROF, *clock(signal.ITIMER_PROF), blocked=True)
u = time.process_time(); hard = resource.getrlimit(resource.RLIMIT_CPU)[1]
run('too much time', signal.SIGXCPU, lambda: resource.setrlimit(resource.RLIMIT_CPU, (int(u) + 1, hard)), lambda: resource.setrlimit(resource.RLIMIT_CPU, (hard, hard)), want=1)
print('end')
