# A program wakes another and then only computes: the other answers before that work is done, also when his waker has used up its turn. Work is counted, not timed: a slow machine changes nothing
import os, select, socket, time
def work(n):
    for _ in range(n): pass
n = 1 << 16
while True:
    t = time.monotonic(); work(n)
    if time.monotonic() - t > 0.06: break
    n *= 2
def rounds(kind, before):
    a, b = socket.socketpair(); x, y = socket.socketpair(); r, w = os.pipe(); pid = os.fork()
    if pid == 0:
        a.close(); p = select.poll(); p.register(b, select.POLLIN); os.write(w, b'r')
        while True:
            if kind == 'poll': p.poll()
            if not b.recv(1): os._exit(0)
            os.write(w, b'x')
    b.close(); os.read(r, 1); late = 0
    for _ in range(40):
        time.sleep(0.004)
        for _ in range(before): x.send(b'q'); y.recv(1)
        a.send(b'x'); work(n); late += not select.select([r], [], [], 0)[0]; os.read(r, 1)
    a.close(); os.waitpid(pid, 0); print(kind, 'after', before, 'calls to itself: answers that came too late', late, flush=True)
for kind in 'recv', 'poll':
    for before in 0, 50: rounds(kind, before)
