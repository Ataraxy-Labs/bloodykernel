# A folder can be deeper than a path may be long. What is said of a place whose path does not fit?
import ctypes, errno, os
L = ctypes.CDLL(None, use_errno=True)
L.syscall.restype = ctypes.c_long
def asked(r): return r if r >= 0 else errno.errorcode[ctypes.get_errno()]
def cwd(room): return asked(L.syscall(79, ctypes.create_string_buffer(room), ctypes.c_ulong(room)))
def link(p, room=8192): return asked(L.syscall(89, p.encode(), ctypes.create_string_buffer(room), ctypes.c_ulong(room)))
def told(f):
    try: return f()
    except OSError as e: return errno.errorcode[e.errno]
def here(name):
    fd = os.open('.', os.O_RDONLY)
    print(name, 'getcwd', cwd(100), cwd(4096), cwd(65536), 'cwd', link('/proc/self/cwd'), link('/proc/self/cwd', 100), 'fd', link('/proc/self/fd/%d' % fd))
    os.close(fd)
root = '/tmp/deeps'; seg = 'D' * 255
os.mkdir(root); os.chdir(root)
for i in range(15): os.mkdir(seg); os.chdir(seg)
n = len(os.getcwd()); here('15 down')
for total in (4084, 4085, 4086, 4094, 4095, 4096, 4097):
    name = 'E' * (total - n - 1); os.mkdir(name); os.chdir(name); here(total)
    os.rmdir('../' + name); print(total, 'gone', cwd(4096), link('/proc/self/cwd')); os.chdir('/tmp/deeps')
    for i in range(15): os.chdir(seg)
for i in range(3): os.mkdir(seg); os.chdir(seg); here(16 + i)
fd = os.open('F' * 250, os.O_RDWR | os.O_CREAT); print('a file', link('/proc/self/fd/%d' % fd), os.fstat(fd).st_nlink)
print('through the link', told(lambda: os.stat('/proc/self/fd/%d' % fd).st_nlink), told(lambda: os.stat('/proc/self/cwd/' + 'F' * 250).st_nlink))
print('moved', told(lambda: os.rename('/tmp/deeps/' + seg + '/' + seg, '/tmp/deeps/up')), link('/proc/self/cwd'), cwd(65536))
os.rename('/tmp/deeps/up/' + seg, '/tmp/deeps/on'); here('shorter')
