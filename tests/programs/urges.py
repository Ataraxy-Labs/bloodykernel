# The urgent byte of TCP (MSG_OOB): a read ends before its place, and the place is known until something behind it is read
import errno, fcntl, os, select, socket, struct, termios, time
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s: fcntl.ioctl(s, 0x8914, struct.pack('16sH14x', b'lo', 0x49)) # up
O = socket.MSG_OOB; P = socket.MSG_PEEK
def tried(f):
    try: return f()
    except OSError as e: return errno.errorcode[e.errno]
def pair(inline=0):
    l = socket.socket(); l.bind(('127.0.0.1', 0)); l.listen(1); a = socket.create_connection(l.getsockname()); b = l.accept()[0]; l.close()
    a.setsockopt(6, 1, 1); b.setblocking(False)
    if inline: b.setsockopt(1, 10, 1)
    return a, b
def word(b, c): return struct.unpack('i', fcntl.ioctl(b, c, b'\0' * 4))[0]
def now(b):
    p = select.poll(); p.register(b, 1 | 2 | 0x40 | 0x80); r = p.poll(0)
    return 'poll', r[0][1] if r else 0, 'mark', word(b, 0x8905), 'waiting', word(b, termios.FIONREAD)
def say(a, *what):
    for x in what: a.send(x[0], x[1]) if isinstance(x, tuple) else a.send(x)
    time.sleep(.05)
def read(b, n=99, how=0): return tried(lambda: b.recv(n, how))
for inline in 0, 1:
    print('== among the others' if inline else '== apart')
    a, b = pair(inline); print('nothing', now(b), read(b, 9, O))
    say(a, (b'hello', O)); print('hello', now(b), read(b), now(b)); print(' urgent', read(b, 9, O | P), read(b, 9, O), read(b, 9, O), now(b), read(b), now(b))
    say(a, b'more'); print(' more', now(b), read(b), now(b))
    a, b = pair(inline); say(a, b'one', (b'two!', O), b'three'); print('three', now(b), 'peek', read(b, 99, P), 'read', read(b), now(b), 'peek', read(b, 99, P), 'read', read(b, 2), now(b), read(b, 9, O), read(b))
    a, b = pair(inline); say(a, b'one', (b'!', O)); print('alone', now(b), read(b, 2), now(b), read(b), now(b), read(b)); print(' behind', read(b, 9, O), now(b))
    a, b = pair(inline); say(a, (b'!', O)); print('only that', now(b), read(b), now(b), read(b, 9, O), now(b))
    a, b = pair(inline); say(a, (b'ab!', O), b'cd'); print('urgent first', read(b, 9, O), now(b), read(b), now(b), read(b), now(b))
    a, b = pair(inline); say(a, (b'ab!', O), b'cd'); print('not taken', read(b), read(b), now(b), read(b, 9, O))
    a, b = pair(inline); say(a, (b'ab!', O), b'cd'); b.setblocking(True); print('all of it', read(b, 2, socket.MSG_WAITALL), now(b), read(b, 2, socket.MSG_WAITALL)); a.close(); print(' end', read(b), read(b, 9, O))
    a, b = pair(inline); b.setblocking(True); say(a, (b'ab!', O), b'cd'); a.close(); print('waits for all', read(b, 9, socket.MSG_WAITALL), read(b, 9, socket.MSG_WAITALL), read(b, 9, socket.MSG_WAITALL))
    a, b = pair(inline); say(a, b'x' * 70000, (b'!', O), b'y' * 70000); n = []
    while True:
        r = read(b, 200000)
        if isinstance(r, str): break
        n.append((sum(r.count(c) for c in b'x!y'), r[:1] + r[-1:])); 
    whole = sum(x[0] for x in n); print('long', whole, 'never over the mark', all(x[1] in (b'xx', b'yy', b'!y') for x in n))
    a, b = pair(inline); say(a, b'one', (b'two!', O), b'three'); print('by readv', [tried(lambda: os.readv(b.fileno(), [bytearray(2), bytearray(50)])) for _ in range(3)], 'recvmsg', now(b))
    a, b = pair(inline); r, w = os.pipe(); say(a, b'one', (b'two!', O), b'three'); print('by splice', [tried(lambda: os.splice(b.fileno(), w, 99, flags=2)) for _ in range(1)], now(b))
    a, b = pair(inline); say(a, b'one', (b'A', O), b'two', (b'B', O), b'three'); print('two of them', now(b), read(b, 9, O | P), read(b), now(b), read(b))
    a, b = pair(inline); say(a, b'one', (b'A', O)); r = read(b, 9, O); say(a, b'two', (b'B', O)); print(' the first one taken', r, now(b), read(b), read(b, 9, O), read(b))
    a, b = pair(inline); say(a, b'one', (b'A', O)); r = read(b); say(a, b'two', (b'B', O)); print(' the reader right before it', r, now(b), read(b), read(b, 9, O), read(b))
    a, b = pair(inline); e = select.epoll(); e.register(b, select.EPOLLIN | select.EPOLLPRI | select.EPOLLET); say(a, b'one'); print('epoll', [x[1] for x in e.poll(.1)], end=' '); say(a, (b'!', O)); print([x[1] for x in e.poll(.1)], [x[1] for x in e.poll(.02)])
