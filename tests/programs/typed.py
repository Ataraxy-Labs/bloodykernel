# terminals: a write longer than they hold waits for whoever reads and loses nothing, from the program's side and from the other. Prints the same on Linux and on Bloody Kernel.
import ctypes, errno, os, pty, select, signal, sys, termios, threading, time, tty
sys.stdout.reconfigure(line_buffering=True)
L = ctypes.CDLL(None, use_errno=True)
me = threading.main_thread().ident
signal.alarm(100); signal.signal(signal.SIGUSR1, lambda *a: None); signal.siginterrupt(signal.SIGUSR1, True)
def cut(after): t = threading.Timer(after, lambda: signal.pthread_kill(me, signal.SIGUSR1)); t.start(); return t
def pair(least=1, tenths=0):
    m, s = pty.openpty(); tty.setraw(s); a = termios.tcgetattr(s); a[6][termios.VMIN] = least; a[6][termios.VTIME] = tenths; termios.tcsetattr(s, 0, a); return m, s
def reader(fd, n, wait):
    got = []
    def run():
        time.sleep(wait)
        while sum(map(len, got)) < n and select.select([fd], [], [], 2)[0]: got.append(os.read(fd, 5000))
    t = threading.Thread(target=run); t.start(); return t, got
# libc's write: Python begins a call anew that a signal ended
data = bytes(i * 7 % 251 for i in range(200000))
m, s = pair()
for name, a, b in (('program', s, m), ('master', m, s)):
    t, got = reader(b, len(data), .3); k = os.write(a, data); t.join(); print(name, 'writes', k, b''.join(got) == data)
    t, got = reader(b, 90000, .3); k = os.writev(a, [data[:9], data[9:50000], b'', data[50000:90000]]); t.join(); print(name, 'writes parts', k, b''.join(got) == data[:90000])
    os.set_blocking(a, False); n = 0
    for size in (4096, 1, 4096, 1): # Linux moves some of it on a little later
        try:
            while n < 1 << 20: n += os.write(a, data[:size])
        except BlockingIOError: time.sleep(.1)
    print(name, 'is full', 4096 <= n < 200000, select.select([], [a], [], 0)[1])
    os.set_blocking(a, True); c = cut(.3); ctypes.set_errno(0); print('then it waits', L.write(a, b'more', 4), errno.errorcode.get(ctypes.get_errno())); c.join()
    t, got = reader(b, n, 0); t.join(); print('all of it came', sum(map(len, got)) == n, select.select([], [a], [], 1)[1] == [a])
os.close(m); os.close(s)
print('end')
