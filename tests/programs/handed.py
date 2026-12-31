# terminals set to wait for several bytes: what came before a read is cut short is handed over. Prints the same on Linux and on Bloody Kernel.
import ctypes, errno, os, pty, select, signal, sys, termios, threading, time, tty
sys.stdout.reconfigure(line_buffering=True)
L = ctypes.CDLL(None, use_errno=True)
me = threading.main_thread().ident
signal.alarm(100); signal.signal(signal.SIGUSR1, lambda *a: None); signal.siginterrupt(signal.SIGUSR1, True)
def cut(after): t = threading.Timer(after, lambda: signal.pthread_kill(me, signal.SIGUSR1)); t.start(); return t
def pair(least=1, tenths=0):
    m, s = pty.openpty(); tty.setraw(s); a = termios.tcgetattr(s); a[6][termios.VMIN] = least; a[6][termios.VTIME] = tenths; termios.tcsetattr(s, 0, a); return m, s
# not by os.read and os.write: Python begins a call anew that a signal ended
def read(fd, n):
    "what the call says, and what is in the memory it was given"
    b = ctypes.create_string_buffer(b'-' * n, n); ctypes.set_errno(0); k = L.read(fd, b, n); return k if k >= 0 else errno.errorcode[ctypes.get_errno()], b.raw
def left(fd):
    os.set_blocking(fd, False)
    try: return os.read(fd, 99)
    except OSError as e: return errno.errorcode[e.errno]
    finally: os.set_blocking(fd, True)
# five bytes are wanted and two come: they are the program's, whatever ends the call
for tenths in (0, 30):
    m, s = pair(5, tenths); c = cut(.4); os.write(m, b'ab'); print('cut short', read(s, 9)); c.join(); print('left', left(s))
    c = cut(.4); print('nothing came', read(s, 9)); c.join()
    c = cut(.4); os.write(m, b'cd'); a = bytearray(b'-'); b = bytearray(b'-' * 8); print('in parts', os.readv(s, [a, b]), bytes(a + b)); c.join()
    os.write(m, b'abcdefg'); print('enough', read(s, 9), 'fewer', (os.write(m, b'xyz'), read(s, 3))); os.close(m); os.close(s)
m, s = pair(5, 3); t0 = time.time(); os.write(m, b'ab'); threading.Timer(.15, os.write, (m, b'c')).start(); print('time is up', read(s, 9), .4 < time.time() - t0 < 2)
threading.Timer(.2, os.write, (m, b'late!')).start(); print('no time before the first byte', read(s, 9)); os.close(m); os.close(s)
m, s = pair(0, 3); t0 = time.time(); print('time alone', read(s, 9), .25 < time.time() - t0 < 2); threading.Timer(.1, os.write, (m, b'x')).start(); print(read(s, 9)); os.close(m); os.close(s)
m, s = pair(5, 0); os.write(m, b'ab'); threading.Timer(.3, os.close, (m,)).start(); print('hung up', read(s, 9))
print('end')
