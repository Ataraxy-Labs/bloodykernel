# copying onto the end of a file, by every way there is
import os, subprocess
os.chdir('/tmp'); open('a', 'w').write('AAAA\n')
def fresh(): open('b', 'w').write('0123456789\n')
def T(n, f):
    fresh()
    try: r = f()
    except OSError as e: r = e.errno
    print(n, r, open('b').read().split(), flush=True)
def both(): return os.open('a', os.O_RDONLY), os.open('b', os.O_WRONLY | os.O_APPEND)
def pipe():
    r, w = os.pipe(); os.write(w, b'PIPE\n'); return r, both()[1]
T('cat', lambda: subprocess.run('cat a >> b; cat a a >> b', shell=True).returncode)
T('range', lambda: os.copy_file_range(*both(), 5)); T('sendfile', lambda: os.sendfile(*both()[::-1], 0, 5)); T('splice', lambda: os.splice(*pipe(), 5))
T('cp', lambda: subprocess.run('cp a b', shell=True).returncode); T('dd', lambda: subprocess.run('dd if=a of=b oflag=append conv=notrunc 2>/dev/null', shell=True).returncode)
