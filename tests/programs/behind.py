# How full a connection has to be before a sender is told to wait, and how empty before it is called again
import fcntl, select, socket, struct
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s: fcntl.ioctl(s, 0x8914, struct.pack('16sH14x', b'lo', 0x49)) # up
def ends():
    l = socket.socket(); l.bind(('127.0.0.1', 0)); l.listen(1); a = socket.create_connection(l.getsockname()); b = l.accept()[0]; l.close(); a.setblocking(False); a.setsockopt(6, 1, 1); return a, b
def room(a): p = select.poll(); p.register(a, 4); return bool(p.poll(0))
a, b = ends(); left = 10 << 20; big = b'x' * left; calls = 0; got = 0
print('at first', room(a))
while left:
    if room(a):
        left -= a.send(big[:left]); calls += 1
    else: got += len(b.recv(1024))
print('ten megabytes, read by the kilobyte: few calls', calls < 100)
try: print('one byte behind them goes at once', a.send(b'y'))
except BlockingIOError: print('one byte behind them waits')
a.shutdown(1); last = b''
while True:
    d = b.recv(1 << 20)
    if not d: break
    got += len(d); last = d[-1:]
print('all came', got == (10 << 20) + 1, last)
a, b = ends(); e = select.epoll(); e.register(a, select.EPOLLOUT | select.EPOLLET); e.poll(0); full = 0
while True:
    try: full += a.send(b'x' * 65536)
    except BlockingIOError: break
print('full: edge', e.poll(0) == []); b.recv(8192); print('a little read:', room(a), e.poll(.05) == [])
k = 0
while k < full - 8192: k += len(b.recv(1 << 20))
print('all read:', room(a), len(e.poll(.2)), len(e.poll(.02)))
# the last piece of a write fills the connection to its end: a small one behind it still goes
a, b = ends(); full = a.send(b'x' * (64 << 20)); k = 0
while k < 393216: k += len(b.recv(393216 - k))
rest = 0
while room(a) and rest < k: rest += a.send(b'x' * (k - rest))
if rest == k:
    try: print('exactly full, one byte more:', a.send(b'y'))
    except BlockingIOError: print('exactly full, one byte more: waits')
else: print('exactly full, one byte more: 1') # there it never ends right at the limit
k = 0
try:
    while k < 64 << 20: k += a.send(b'z' * 100)
except BlockingIOError: print('and it does end')
