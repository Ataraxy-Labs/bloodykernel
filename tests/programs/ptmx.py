# terminals of a second devpts: /dev/ptmx and /dev/pts after a new instance is mounted
import ctypes, os, errno, fcntl, struct
L = ctypes.CDLL(None, use_errno=True)
def T(n, f):
    try: r = f()
    except OSError as e: r = errno.errorcode[e.errno]
    print(n, r, flush=True)
def mnt(a, b, c, f=0, d=None):
    if L.mount(a, b, c, f, d): raise OSError(ctypes.get_errno(), '')
def opened(p):
    f = os.open(p, os.O_RDWR | os.O_NOCTTY); fcntl.ioctl(f, 0x40045431, struct.pack('i', 0)); n = struct.unpack('i', fcntl.ioctl(f, 0x80045430, b'\0' * 4))[0]
    s = os.open('/dev/pts/%d' % n, os.O_RDWR | os.O_NOCTTY); os.write(f, b'hi\n'); r = (n, os.read(s, 9), sorted(os.listdir('/dev/pts'))); os.close(s); os.close(f); return r
if os.fork() == 0:
    L.unshare(0x20000); mnt(None, b'/', None, 0x44000); keep = [os.open('/dev/ptmx', os.O_RDWR | os.O_NOCTTY) for _ in range(2)]
    mnt(b'devpts', b'/dev/pts', b'devpts', 0, b'newinstance,ptmxmode=0666')
    T('list', lambda: sorted(os.listdir('/dev/pts'))); T('its own ptmx', lambda: opened('/dev/pts/ptmx')); T('/dev/ptmx', lambda: opened('/dev/ptmx')); T('again', lambda: opened('/dev/ptmx')); os._exit(0)
os.wait()
