# An epoll changes while somebody sleeps for it: who sleeps hears of it, whoever made the change and however the sleeper asks.
import os, select, socket, threading, time
def timed(ask, change, before=lambda: None):
    "a thread asks and sleeps, the first one changes something a moment later"
    out = []; before()
    def sleeper(): out.append(ask())
    t = threading.Thread(target=sleeper); t.start(); time.sleep(.3); asleep = not out; change(); t.join(); return 'slept' if asleep else 'did not sleep', out[0]
def full():
    r, w = os.pipe(); os.write(w, b'x'); return r, w
LONG = 20
for name, asked_first in (('fresh', False), ('asked before by the one who changes it', True), ('asked before by both', None)):
    for how in ('epoll', 'poll', 'select', 'nested'):
        for what in ('a new one', 'set anew', 'a pipe written later'):
            e = select.epoll(); r, w = full(); r2, w2 = os.pipe(); o = select.epoll(); o.register(e, select.EPOLLIN)
            if what == 'set anew': e.register(r, 0)
            if asked_first is not False: e.poll(0); o.poll(0)
            if asked_first is None: t = threading.Thread(target=lambda: e.poll(0)); t.start(); t.join()
            p = select.poll(); p.register(e, select.POLLIN)
            ask = {'epoll': lambda: [x for f, x in e.poll(LONG)], 'poll': lambda: [x for f, x in p.poll(LONG * 1000)], 'select': lambda: len(select.select([e], [], [], LONG)[0]), 'nested': lambda: [x for f, x in o.poll(LONG)]}[how]
            def change():
                if what == 'a new one': e.register(r, select.EPOLLIN)
                elif what == 'set anew': e.modify(r, select.EPOLLIN)
                else: e.register(r2, select.EPOLLIN); time.sleep(.1); os.write(w2, b'y')
            a = time.time(); got = timed(ask, change); print(name, how, what, *got, 'at once' if time.time() - a < 5 else 'late', flush=True)
            for x in (r, w, r2, w2): os.close(x)
            o.close(); e.close()
# a child has the same epoll
e = select.epoll(); r, w = full(); e.poll(0)
a = time.time(); pid = os.fork()
if pid == 0: time.sleep(.3); e.register(r, select.EPOLLIN); os._exit(0)
print('by a child', [x for f, x in e.poll(LONG)], 'at once' if time.time() - a < 5 else 'late'); os.waitpid(pid, 0)
# the one thread changes what it asks itself
e = select.epoll(); l = []
for i in range(5): l.append(full()); e.register(l[-1][0], select.EPOLLIN); l and len(l) % 2 and l.append(full())
print('alone', len(e.poll(0)), end=' ')
for r, w in l[:1]: e.modify(r, 0)
print(len(e.poll(0)), end=' '); e.modify(l[0][0], select.EPOLLIN); print(len(e.poll(0)), end=' '); e.unregister(l[0][0]); print(len(e.poll(0)))
