# peer.py MINE QEMUS : the other machine on the wire of a QEMU (-netdev socket,udp=). It answers UDP by the port it is sent to
import socket, struct, sys
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(('127.0.0.1', int(sys.argv[1]))); to = ('127.0.0.1', int(sys.argv[2])); ME = b'\x02\0\0\0\x09\x01'
def sm(b):
    b += b'\0' * (len(b) % 2); n = sum(struct.unpack('!%dH' % (len(b) // 2), b))
    while n >> 16: n = (n & 65535) + (n >> 16)
    return ~n & 65535
def ip(src, dst, proto, d):
    h = struct.pack('!BBHHHBBH4s4s', 0x45, 0, 20 + len(d), 1, 0, 64, proto, 0, src, dst); return h[:10] + struct.pack('!H', sm(h)) + h[12:] + d
def icmp(f, kind, code, word=0, most=548, by=None):
    q = f[14:14 + struct.unpack('!H', f[16:18])[0]][:20 + most]; d = struct.pack('!BBHI', kind, code, 0, word) + q; d = d[:2] + struct.pack('!H', sm(d)) + d[4:]
    s.sendto(f[6:12] + ME + b'\x08\0' + ip(by or f[30:34], f[26:30], 1, d), to)
while True:
    f = s.recv(70000)
    if f[12:14] == b'\x08\x06' and f[20:22] == b'\0\1' and f[38:42] not in (f[28:32], bytes([10, 0, 2, 77])): s.sendto(f[6:12] + ME + f[12:20] + b'\0\2' + ME + f[38:42] + f[22:32] + b'\0' * 18, to)
    if f[12:14] != b'\x08\0' or f[23] not in (6, 17) or struct.unpack('!H', f[20:22])[0] & 0x1fff: continue
    p = struct.unpack('!H', f[36:38])[0]; R = bytes([10, 0, 2, 9])
    if 1000 <= p < 1016: icmp(f, 3, p - 1000)
    elif p == 1103: icmp(f, 3, 3, most=8)
    elif p == 1204: icmp(f, 3, 4, 1400, by=R)
    elif 5000 <= p < 7000: icmp(f, 3, 3, most=p - 5000)
    elif p == 2000: icmp(f, 11, 0, by=R)
    elif p == 3000: icmp(f, 12, 0, 0x14000000)
    elif p == 4000 and f[23] == 17:
        u = f[34:34 + struct.unpack('!H', f[38:40])[0]]; s.sendto(f[6:12] + ME + b'\x08\0' + ip(f[30:34], f[26:30], 17, u[2:4] + u[:2] + u[4:6] + b'\0\0' + u[8:]), to)
