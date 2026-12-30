# /proc/PID/task/TID/syscall says of each thread what that one waits in, not what the first one does
import ctypes, os, subprocess, sys, threading, time
C = '''
import ctypes, os, sys, threading, time
L = ctypes.CDLL(None); r, w = os.pipe(); w32 = ctypes.c_uint32(5); ids = {}
def run(name, *a):
    def f(): ids[name] = threading.get_native_id(); L.syscall(*[ctypes.c_long(x) for x in a])
    threading.Thread(target=f, daemon=True).start()
b = ctypes.create_string_buffer(100)
run('read', 0, r, ctypes.addressof(b), 77); run('poll', 7, 0, 0, 5000000); run('futex', 202, ctypes.addressof(w32), 0, 5, 0)
while len(ids) < 3: time.sleep(.01)
time.sleep(.3); print(os.getpid(), r, *ids.values(), flush=True); sys.stdin.read()
'''
p = subprocess.Popen([sys.executable, '-c', C], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
pid, r, *ids = map(int, p.stdout.readline().split()); time.sleep(.3)
def say(path): l = open(path).read().split(); return len(l), l[0], [int(x, 16) for x in l[1:7]] if len(l) > 6 else l
def short(x): n, no, a = x; return n, no, {'0': [a[0] == r, a[2]], '7': a[:3], '202': a[1:4]}.get(no)
print('process', short(say(f'/proc/{pid}/syscall')))
print('first', short(say(f'/proc/{pid}/task/{pid}/syscall')))
for name, t in zip(('read', 'poll', 'futex'), ids): print(name, short(say(f'/proc/{pid}/task/{t}/syscall')), short(say(f'/proc/{t}/syscall')))
p.stdin.close(); print('over', p.wait())
