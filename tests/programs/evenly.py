# Several listeners at one port (SO_REUSEPORT): each gets some, however the others' ports are chosen; and one connection takes one port
import fcntl, socket, struct
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s: fcntl.ioctl(s, 0x8914, struct.pack('16sH14x', b'lo', 0x49)) # up
def many(fam, host, typ, n):
    out = []; port = 0
    for _ in range(n):
        s = socket.socket(fam, typ); s.setsockopt(1, 15, 1); s.bind((host, port)); port = s.getsockname()[1]
        if typ == socket.SOCK_STREAM: s.listen(200)
        s.setblocking(False); out.append(s)
    return port, out
def came(s):
    k = 0
    try:
        while True:
            if s.type == socket.SOCK_STREAM: s.accept()[0].close()
            else: s.recv(9)
            k += 1
    except BlockingIOError: return k
for fam, host in (socket.AF_INET, '127.0.0.1'), (socket.AF_INET6, '::1'):
    for typ in socket.SOCK_STREAM, socket.SOCK_DGRAM:
        for n in 2, 3, 4:
            for step in 1, 2, n: # clients with ports of their own, so far from each other; 0: whatever they are given
                port, all_ = many(fam, host, typ, n); held = []; got = [0] * n
                for i in range(120):
                    c = socket.socket(fam, typ); c.setsockopt(1, 2, 1)
                    if step != 1:
                        try: c.bind((host, 20000 + i * step))
                        except OSError: pass
                    c.connect((host, port)); held.append(c)
                    if typ == socket.SOCK_DGRAM: c.send(b'x')
                got = [came(s) for s in all_]
                print(host, 'tcp' if typ == socket.SOCK_STREAM else 'udp', n, 'step', step, 'all came', sum(got) == 120, 'each has some', min(got) >= 120 // n // 4)
                for c in held + all_: c.close()
# one sender always finds the same one
port, all_ = many(socket.AF_INET, '127.0.0.1', socket.SOCK_DGRAM, 4); c = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); c.bind(('127.0.0.1', 0))
for _ in range(20): c.sendto(b'x', ('127.0.0.1', port))
print('one sender', sorted(came(s) for s in all_))
