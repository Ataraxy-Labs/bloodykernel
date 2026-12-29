"""What a program is told of its own paths when its top folder is not the machine's: chroot and pivot_root, on a file system of its own, on a layer, on a bind mount."""
import os, subprocess, sys, shutil
if len(sys.argv) > 1:
    me = '/proc/self/'; f = os.open('/w/file', os.O_RDONLY); os.chdir('/w')
    maps = sorted({l.split(None, 5)[5].strip() for l in open(me + 'maps') if '/' in l})
    print(sys.argv[1], 'exe', os.readlink(me + 'exe'), 'cwd', os.readlink(me + 'cwd'), 'root', os.readlink(me + 'root'), 'fd', os.readlink(me + f'fd/{f}'), 'getcwd', os.getcwd(), 'python in maps', [m for m in maps if 'python3' in m and 'lib' not in m], 'maps all from the top', all(os.path.exists(m) for m in maps), 'outside seen', any(m.startswith(('/tmp', '/r/', '/box')) for m in maps), flush=True)
    sys.exit()
def sh(c): return subprocess.run(['sh', '-c', c], capture_output=True, text=True)
os.makedirs('/tmp/jail', exist_ok=True); sh('mount -t tmpfs j /tmp/jail')
R = '/tmp/jail/r'; os.makedirs(R + '/w'); open(R + '/w/file', 'w').write('x')
real = os.path.realpath(sys.executable)
need = {real} | {l.split(None, 5)[5].strip() for l in open('/proc/self/maps') if '/' in l and '.so' in l} | {'/bin/busybox', '/p/jail.py'}
for l in sh('ldd ' + real + ' /bin/busybox 2>/dev/null').stdout.split(): need |= {l} if l.startswith('/') and not l.endswith(':') and os.path.exists(l) else set()
lib = os.path.dirname(os.__file__); shutil.copytree(lib, R + lib, symlinks=True, ignore=shutil.ignore_patterns('test', 'site-packages', '__pycache__', 'idlelib', 'tkinter', 'ensurepip'))
for p in need:
    if os.path.exists(p): os.makedirs(R + os.path.dirname(p), exist_ok=True); shutil.copy2(p, R + p)
def ask(top, name, how):
    os.makedirs(top + '/proc', exist_ok=True); sh(f'mount -t proc p {top}/proc')
    r = sh(f'{how} {real} -S /p/jail.py "{name}"'); print(r.stdout.replace(real, 'PYTHON').strip() or f'{name} said nothing: ' + r.stderr.strip()[-200:].replace('\n', ' '), flush=True)
    r = sh(f'{how} /bin/busybox readlink /proc/self/exe'); print(name, 'busybox', r.stdout.strip(), r.returncode, flush=True)
ask(R, 'chroot', f'chroot {R}')
os.makedirs('/tmp/jail/box/a'); sh(f'mount --bind {R} /tmp/jail/box/a'); ask('/tmp/jail/box/a', 'bind', 'chroot /tmp/jail/box/a')
for d in 'uwm': os.makedirs('/tmp/jail/l/' + d)
print('layer', sh(f'mount -t overlay -o lowerdir={R},upperdir=/tmp/jail/l/u,workdir=/tmp/jail/l/w o /tmp/jail/l/m').returncode); ask('/tmp/jail/l/m', 'layer', 'chroot /tmp/jail/l/m')
os.makedirs('/tmp/jail/l/m/old', exist_ok=True)
open('/tmp/jail/pv', 'w').write('mount --make-rprivate /; cd /tmp/jail/l/m; pivot_root . old; exec "$@"'); ask('/tmp/jail/l/m', 'pivot', 'unshare -m sh /tmp/jail/pv')
r = sh(f'chroot {R} /bin/busybox --install -s /bin; readlink {R}/bin/sh; chroot {R} /bin/sh -c "echo a shell from the links"'); print('links', r.stdout.split('\n')[:2], r.returncode)
