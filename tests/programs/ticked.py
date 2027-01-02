# Timers go off when they are due while more programs than processors give way to each other all the time.
import os, signal, time
def child(f):
    r, w = os.pipe(); p = os.fork()
    if p == 0:
        os.close(r)
        try: os.write(w, f().encode())
        finally: os._exit(0)
    os.close(w); return p, r
def said(c):
    s = b''
    while b := os.read(c[1], 4096): s += b
    os.close(c[1]); os.waitpid(c[0], 0); return s.decode()
def gives():
    while True: os.sched_yield()
def busy_until(ok, most):
    end = time.monotonic() + most
    while not ok() and time.monotonic() < end: os.sched_yield()
hits = []
def hit(*_): hits.append(time.monotonic())
def every():
    "one that comes back every 20 ms"
    signal.signal(signal.SIGALRM, hit); signal.setitimer(signal.ITIMER_REAL, .02, .02)
    busy_until(lambda: len(hits) >= 20, 10); signal.setitimer(signal.ITIMER_REAL, 0)
    return f'again and again: {len(hits) >= 20}'
def moved(first, then):
    "set for `first` seconds, and at once for `then` seconds instead"
    def f():
        signal.signal(signal.SIGALRM, hit); signal.setitimer(signal.ITIMER_REAL, first)
        before = time.monotonic(); signal.setitimer(signal.ITIMER_REAL, then); after = time.monotonic(); busy_until(lambda: hits, 10)
        came = hits[0] if hits else 99
        return f'from {first} s to {then} s: not early {came - before > then - .002}, not late {came - after < then + .3}, once {len(hits) == 1}'
    return f
def sleeper():
    "nobody but the timer wakes this one"
    signal.signal(signal.SIGALRM, hit); t = time.monotonic(); signal.setitimer(signal.ITIMER_REAL, .1); signal.pause()
    late = time.monotonic() - t - .1
    return f'asleep: not early {late > -.002}, not late {late < .3}'
def second():
    t = time.monotonic(); signal.signal(signal.SIGALRM, hit); signal.alarm(1); busy_until(lambda: hits, 10)
    return f'alarm(1): not early {hits and hits[0] - t > .99}, not late {hits and hits[0] - t < 1.4}'
def stopped():
    signal.signal(signal.SIGALRM, hit); signal.setitimer(signal.ITIMER_REAL, .1); signal.setitimer(signal.ITIMER_REAL, 0)
    busy_until(lambda: False, .3); return f'taken back: {len(hits)} came'
for title, n in (('alone', 0), ('with twelve that give way', 12)):
    print(title, flush=True)
    others = [child(gives) for _ in range(n)]
    # one far off stands first, so that the near ones have to come before it
    far = child(lambda: (signal.setitimer(signal.ITIMER_REAL, 60), signal.pause(), '')[2])
    time.sleep(.05)
    for c in [child(f) for f in (every, moved(5, .1), moved(.2, .4), sleeper, second, stopped)]: print(' ', said(c), flush=True)
    for p, r in others + [far]: os.kill(p, 9); os.waitpid(p, 0); os.close(r)
