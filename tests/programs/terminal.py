# terminals, and stopping and continuing programs. Prints the same on Linux and on Bloody Kernel.
import os, pty, tty, termios, signal, time, select, fcntl, struct, errno, sys
def T(name, f):
    try: print(name, f(), flush=True)
    except BaseException as e: print(name, 'raised', repr(e), flush=True)
def fork(f):
    p = os.fork()
    if p == 0:
        try: f()
        except BaseException as e: print('kid', repr(e), flush=True)
        finally: os._exit(7)
    return p
def rd(fd, wait=.3, gap=.05):
    o = b''
    while select.select([fd], [], [], wait)[0]:
        try: b = os.read(fd, 4096)
        except OSError as e: return o, errno.errorcode[e.errno]
        if not b: return o, 'end'
        o += b; wait = gap
    return o
def E(f, *a):
    try: return f(*a)
    except OSError as e: return errno.errorcode[e.errno]
def stop():
    p = fork(lambda: time.sleep(9)); os.kill(p, 19); a = os.waitpid(p, os.WUNTRACED); st = open(f'/proc/{p}/stat').read().split()[2]; b = os.waitpid(p, os.WUNTRACED | os.WNOHANG); os.kill(p, 18); c = os.waitpid(p, os.WCONTINUED); d = os.waitpid(p, os.WNOHANG | 11); os.kill(p, 19); w = os.waitid(os.P_PID, p, os.WSTOPPED); os.kill(p, 9); e = os.waitpid(p, 0); return a[1], st, b, c[1], d, (w.si_code, w.si_status), e[1]
T('stop', stop)
def sleep_on():
    r, w = os.pipe()
    def kid(): t = time.time(); time.sleep(.1); os.write(w, b'slept' if time.time()-t < .3 else b'late')
    p = fork(kid); time.sleep(.02); os.kill(p, 19); time.sleep(.02); os.kill(p, 18); os.waitpid(p, 0); return os.read(r, 9)
T('sleep through a stop', sleep_on)
def pair():
    m, s = pty.openpty(); o = [os.ttyname(s).startswith('/dev/pts/'), os.isatty(m), os.isatty(s)]
    os.write(m, b'ab\x7fc\n'); o += [rd(m), os.read(s, 9)]; os.write(s, b'x\ny\tz\n'); o.append(rd(m)); os.write(m, b'one two\x17w\x15k\x01\n'); o += [rd(m), os.read(s, 99)]
    os.write(m, b'a\nb\n'); o += [os.read(s, 99), os.read(s, 1), os.read(s, 1)]; os.write(m, b'\x04'); o.append(os.read(s, 9)); os.write(m, b'pa\x04'); o.append(os.read(s, 9)); os.write(m, b'\x16\x03\n'); o += [os.read(s, 9)]; rd(m)
    a = termios.tcgetattr(s); o += [[hex(x) for x in a[:4]], a[6][:17]]
    tty.setraw(s); os.write(m, b'\x03\r\n'); o += [os.read(s, 9), rd(m)]; os.write(s, b'r\n'); o.append(rd(m)); os.set_blocking(s, False); o.append(E(os.read, s, 1))
    a = termios.tcgetattr(s); a[6][termios.VMIN] = 0; a[6][termios.VTIME] = 1; termios.tcsetattr(s, 0, a); os.set_blocking(s, True); t = time.time(); o += [os.read(s, 9), .09 < time.time()-t < .3]
    fcntl.ioctl(m, termios.TIOCSWINSZ, struct.pack('4H', 24, 80, 0, 0)); o.append(os.get_terminal_size(s)); os.close(s); o.append(rd(m)); os.close(m); return o
T('terminal', pair)
def gone(): m, s = pty.openpty(); os.close(m); return E(os.read, s, 1), E(os.write, s, b'x'), E(os.isatty, s)
T('other side closed', gone)
def run(f):
    p, m = pty.fork()
    if p == 0:
        try: f()
        except BaseException as e: print('kid', repr(e), flush=True)
        finally: sys.stdout.flush(); os._exit(3)
    return p, m
def ctrl_c():
    def kid(): signal.signal(2, signal.SIG_DFL); print(os.getpid() == os.getsid(0) == os.tcgetpgrp(0), os.isatty(0), open('/dev/tty').isatty(), flush=True); time.sleep(9)
    p, m = run(kid); a = rd(m); os.write(m, b'\x03'); return a, os.waitpid(p, 0)[1], rd(m)
T('ctrl c', ctrl_c)
def hang():
    def kid(): signal.signal(1, lambda *a: os._exit(44)); print('up', flush=True); time.sleep(9)
    p, m = run(kid); rd(m); os.close(m); return os.waitpid(p, 0)[1] >> 8
T('hang up', hang)
def resized():
    def kid(): signal.signal(28, lambda *a: print('size', os.get_terminal_size(), flush=True)); print('up', flush=True); time.sleep(.3)
    p, m = run(kid); rd(m); fcntl.ioctl(m, termios.TIOCSWINSZ, struct.pack('4H', 7, 9, 0, 0)); a = rd(m); os.waitpid(p, 0); return a
T('resize', resized)
def jobs():
    def kid():
        signal.signal(22, signal.SIG_IGN)
        def job(): os.setpgid(0, 0); signal.signal(22, signal.SIG_DFL); os.read(0, 9); os._exit(5)
        q = os.fork()
        if q == 0: job()
        a = os.waitpid(q, os.WUNTRACED)[1]; os.tcsetpgrp(0, q); os.killpg(q, 18); time.sleep(.05); print('stopped by', a >> 8, flush=True); b = os.waitpid(q, os.WUNTRACED)[1]; os.tcsetpgrp(0, os.getpgrp()); print('then', b >> 8, flush=True); os.tcsetpgrp(0, q); os.killpg(q, 18); print('ended', os.waitpid(q, 0)[1] >> 8, flush=True)
    p, m = run(kid); a = rd(m); os.write(m, b'\x1a'); b = rd(m); os.write(m, b'go\n'); c = rd(m); os.waitpid(p, 0); return a, b, c
T('jobs', jobs)
def shell():
    os.environ['PS1'] = '$ '; p, m = pty.fork()
    if p == 0: os.execvp('bash', ['bash', '--norc', '--noprofile', '-i'])
    o = [rd(m, 2, .4)]
    for x in [b'echo hi\n', b'sleep 7\n', b'\x1a', b'jobs\n', b'fg\n', b'\x03', b'echo $?\n', b'tty | cut -c1-9\n', b'stty size\n', b'exit\n']: os.write(m, x); o.append(rd(m, .6, .4)) # the echo comes at once, the answer when two programs were started
    return o, os.waitpid(p, 0)[1] >> 8
T('bash', shell)
