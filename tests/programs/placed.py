# A program reads the number of its processor from its own memory (rseq). It has to be right after every change of program, whichever way the turn came to it.
import ctypes, os, select, threading, time
C = ctypes.CDLL(None, use_errno=True)
told = C.sched_getcpu
n = ctypes.c_uint()
where = ctypes.byref(n)
def asked():
    C.syscall(309, where, None, None); return n.value
def wrong():
    "its memory says one number and the kernel another, five times in a row: once may be a move away and back in between, also on Linux"
    first = told(), asked()
    return first[0] != first[1] and all((told(), asked()) == first for _ in range(4))
def child(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.close(r)
        try: os.write(w, f().encode())
        finally: os._exit(0)
    os.close(w); return p, r
def said(c):
    s = b''
    while b := os.read(c[1], 4096): s += b
    os.close(c[1]); os.waitpid(c[0], 0); return s.decode()
def gives(rounds):
    def f():
        bad = 0
        for _ in range(rounds): os.sched_yield(); bad += wrong()
        return str(bad)
    return f
def talks(rounds, eyes):
    "two that send each other numbers, and wait at an epoll or in a read"
    def f():
        a, b = os.pipe(), os.pipe(); p = os.fork()
        i, o = (b[0], a[1]) if p else (a[0], b[1])
        e = select.epoll(); e.register(i, select.EPOLLIN)
        bad = order = 0
        for k in range(rounds):
            if p: os.write(o, k.to_bytes(4, 'little'))
            if eyes: order += e.poll(20) != [(i, select.EPOLLIN)]
            order += os.read(i, 4) != k.to_bytes(4, 'little'); bad += wrong()
            if not p: os.write(o, k.to_bytes(4, 'little'))
        if p == 0: os._exit((bad > 0) + 2 * (order > 0))
        code = os.waitstatus_to_exitcode(os.waitpid(p, 0)[1])
        return f'{bad + (code & 1)}:{order + (code >> 1)}'
    return f
print('sixteen that give way, wrong numbers', sum(int(said(c)) for c in [child(gives(3000)) for _ in range(16)]), flush=True)
for name, eyes in (('reads', False), ('epoll', True)):
    for more in (0, 8):
        others = [child(gives(3000)) for _ in range(more)]
        got = [said(c).split(':') for c in [child(talks(1500, eyes)) for _ in range(6)]]
        print(f'six pairs, {name}, beside {more}: wrong numbers {sum(int(x[0]) for x in got) + sum(int(said(c)) for c in others)}, out of order {sum(int(x[1]) for x in got)}', flush=True)
