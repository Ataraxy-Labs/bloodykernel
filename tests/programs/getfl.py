# which open flags a file remembers
import os, fcntl, errno
os.chdir('/tmp'); open('f', 'w').close(); os.makedirs('d', exist_ok=True)
F = dict(append=os.O_APPEND, nonblock=os.O_NONBLOCK, nofollow=os.O_NOFOLLOW, sync=os.O_SYNC, dsync=os.O_DSYNC, noatime=os.O_NOATIME, noctty=os.O_NOCTTY, creat=os.O_CREAT, trunc=os.O_TRUNC, cloexec=os.O_CLOEXEC, asyn=os.O_ASYNC)
def show(n, p, fl):
    try: f = os.open(p, fl); print(n, p, hex(fcntl.fcntl(f, fcntl.F_GETFL)), flush=True); os.close(f)
    except OSError as e: print(n, p, errno.errorcode[e.errno], flush=True)
for n, v in F.items(): show(n, 'f', os.O_RDWR | v)
for n in ('nofollow', 'nonblock', 'noatime', 'cloexec'): show(n, 'd', os.O_RDONLY | os.O_DIRECTORY | F[n])
for p in ('/dev/null', '/proc/self/stat', '/dev/zero'): show('nofollow', p, os.O_RDONLY | os.O_NOFOLLOW)
show('path', 'f', os.O_PATH | os.O_NOFOLLOW); show('path', 'd', os.O_PATH | os.O_DIRECTORY)
f = os.open('f', os.O_RDWR | os.O_NOFOLLOW); fcntl.fcntl(f, fcntl.F_SETFL, os.O_APPEND | os.O_NOATIME); print('set', hex(fcntl.fcntl(f, fcntl.F_GETFL)))
