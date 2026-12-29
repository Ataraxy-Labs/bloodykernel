# a signal for a whole program: its first thread takes it as long as it can, however quick the others are. Whoever takes it is woken from its sleep
import ctypes, os, signal, subprocess, sys, threading, time
L = ctypes.CDLL(None); got = []; stop = False
seen = []
for s in (10, 12): signal.signal(s, lambda *a: seen.append(1)); signal.siginterrupt(s, True)
def run():
    while not stop:
        if L.usleep(10000): got.append('other')
ts = [threading.Thread(target=run) for _ in range(3)]; [t.start() for t in ts]
def round(n, sig):
    p = subprocess.Popen([sys.executable, '-c', 'import os,sys,time\nfor i in range(%d): os.read(0, 1); time.sleep(.003); os.kill(%d, %d)' % (n, os.getpid(), sig)], stdin=subprocess.PIPE, bufsize=0)
    got.clear(); seen.clear()
    for i in range(n):
        p.stdin.write(b'x'); end = time.time() + 5 # one that comes between two sleeps wakes nobody. The next is sent when this one was handled: while its handler runs, Linux gives the next to another thread
        while len(seen) <= i and time.time() < end:
            if L.usleep(10000): got.append('first')
    p.stdin.close(); p.wait(); return len(got) > n // 4, sorted(set(got))
print('first thread', round(150, 10), flush=True)
signal.pthread_sigmask(signal.SIG_BLOCK, [12]); print('first thread shut', round(100, 12), flush=True)
stop = True; [t.join() for t in ts]
