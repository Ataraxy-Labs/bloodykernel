# An open of a named pipe that waits for the other side has found its pipe already: what its name means later changes nothing. And it waits through whatever else happens.
import errno, os, signal, threading, time, warnings
warnings.simplefilter("ignore")
os.makedirs('/tmp/waited', exist_ok=True); os.chdir('/tmp/waited')
for x in os.listdir('.'): os.unlink(x)
def state(tid):
    try: return open(f'/proc/self/task/{tid}/stat').read().rsplit(')', 1)[1].split()[0]
    except OSError: return '-'
class Opener:
    def __init__(s, name, how):
        s.said = None; s.fd = -1
        def run():
            s.tid = threading.get_native_id()
            try: s.fd = os.open(name, how); s.said = 'opened'
            except OSError as e: s.said = errno.errorcode[e.errno]
        s.t = threading.Thread(target=run, daemon=True); s.t.start()
        end = time.monotonic() + 20
        while time.monotonic() < end and not (hasattr(s, 'tid') and state(s.tid) == 'S'): time.sleep(0.01)
        time.sleep(0.1)
    def after(s, wait): s.t.join(wait); return s.said or 'waits'
def noise():
    for i in range(50):
        r, w = os.pipe(); os.write(w, b'x'); os.read(r, 1); os.close(r); os.close(w)
        p = os.fork()
        if p == 0: os._exit(0)
        os.waitpid(p, 0)
for how, other, say in ((os.O_RDONLY, os.O_WRONLY, 'reader'), (os.O_WRONLY, os.O_RDONLY, 'writer')):
    os.mkfifo('a'); o = Opener('a', how); noise(); print(say, 'after much else', o.after(0.3))
    f = os.open('a', other); print(say, 'the other side came', o.after(20)); os.close(f); os.close(o.fd); os.unlink('a')
    os.mkfifo('a'); o = Opener('a', how); os.rename('a', 'b'); noise(); print(say, 'renamed', o.after(0.3))
    f = os.open('b', other | os.O_NONBLOCK); print(say, 'the other side came by the new name', o.after(20)); os.close(f)
    if o.fd >= 0: os.close(o.fd)
    os.unlink('b')
    os.mkfifo('a'); k = os.open('a', os.O_PATH); o = Opener('a', how); os.unlink('a'); noise(); print(say, 'removed', o.after(0.3))
    os.mkfifo('a'); n = Opener('a', other); noise(); print(say, 'another pipe by that name', o.after(0.3), n.after(0.3))
    f = os.open(f'/proc/self/fd/{k}', other | os.O_NONBLOCK); print(say, 'the other side came to the one removed', o.after(20), n.after(0.3)); os.close(f); os.close(k)
    f = os.open('a', how | os.O_NONBLOCK); print('the other pipe', n.after(20)); os.close(f)
    for x in (o, n):
        if x.fd >= 0: os.close(x.fd)
    os.unlink('a')
# comes and goes at once: having met is enough
os.mkfifo('c'); o = Opener('c', os.O_RDONLY); os.close(os.open('c', os.O_WRONLY | os.O_NONBLOCK)); print('met for a moment', o.after(20)); os.close(o.fd)
# a signal ends the wait, or begins the open anew: then the name counts again
for flag in (False, True):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        class Out(Exception): pass
        def rang(*_):
            if not flag: raise Out
        signal.signal(signal.SIGUSR1, rang); os.write(w, b'.')
        try: os.close(os.open('c', os.O_RDONLY)); os.write(w, b'opened')
        except Out: os.write(w, b'left')
        except OSError as e: os.write(w, errno.errorcode[e.errno].encode())
        os._exit(0)
    os.close(w); os.read(r, 1); time.sleep(0.5); os.unlink('c')
    os.kill(p, signal.SIGUSR1); print('a signal', 'and on' if flag else 'and out', os.read(r, 99).decode()); os.waitpid(p, 0); os.close(r)
    if not flag: os.mkfifo('c')
