# A terminal of its own, made by somebody without rights: which end is which, and opening it again by its name
import ctypes, errno, fcntl, os, pty, stat, struct, termios
def tried(f):
    try: return f()
    except OSError as e: return errno.errorcode.get(e.errno, e.errno)
def look(who):
    m, s = pty.openpty(); name = os.ttyname(s); t = os.fstat(s)
    print(who, 'number of the master', tried(lambda: struct.unpack('i', fcntl.ioctl(m, 0x80045430, b'\0' * 4))[0] == int(name[9:])), 'of the slave', tried(lambda: fcntl.ioctl(s, 0x80045430, b'\0' * 4)))
    print(' owner', t.st_uid == os.getuid())
    print(' lock seen from the slave', tried(lambda: fcntl.ioctl(s, 0x80045439, b'\0' * 4)), 'packets', tried(lambda: fcntl.ioctl(s, 0x5420, b'\1\0\0\0')))
    n = tried(lambda: os.open(name, os.O_RDWR | os.O_NOCTTY | os.O_CLOEXEC)); print(' again', n if isinstance(n, str) else 'opened')
    if not isinstance(n, str): os.write(n, b'hi\n'); print(' says', os.read(m, 9))
    print(' slave file', tried(lambda: stat.S_ISCHR(os.stat(name).st_mode)), os.readlink('/proc/self/fd/%d' % s) == name, tried(lambda: os.access(name, 6)))
def run(uid):
    k = os.fork()
    if k == 0:
        try:
            if uid: os.setgroups([]); os.setgid(uid); os.setuid(uid)
            look('user %d' % uid)
        except Exception as e: print('broke', repr(e))
        finally: os.sys.stdout.flush(); os._exit(0)
    os.waitpid(k, 0)
# the door is a node of its own, and the terminals are mounted beside it, as in most containers
C = ctypes.CDLL(None, use_errno=True)
def mount(kind, at, opts=b''):
    os.makedirs(at, exist_ok=True)
    if C.mount(b'x', at.encode(), kind, 0, opts) != 0: raise OSError(ctypes.get_errno(), 'mount ' + at)
def beside(at):
    mount(b'tmpfs', at); os.mknod(at + '/ptmx', stat.S_IFCHR | 0o666, 0x502); mount(b'devpts', at + '/pts', b'newinstance,mode=620,ptmxmode=666')
    for door in '/ptmx', '/pts/ptmx':
        m = os.open(at + door, os.O_RDWR | os.O_NOCTTY); fcntl.ioctl(m, 0x40045431, b'\0' * 4)
        s = fcntl.ioctl(m, 0x5441, os.O_RDWR | os.O_NOCTTY); name = os.readlink('/proc/self/fd/%d' % s)
        print('through', door, oct(os.fstat(s).st_mode), 'named', name, 'there', tried(lambda: os.stat(name).st_ino == os.fstat(s).st_ino), 'ttyname', tried(lambda: os.ttyname(s)))
os.sys.stdout.flush()
if not os.path.exists('/dev/pts/ptmx'): mount(b'devpts', '/dev/pts', b'mode=620,ptmxmode=666,gid=5')
os.chmod('/dev/ptmx', 0o666); run(0); run(1000); beside('/tmp/dev')
