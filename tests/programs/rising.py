# Processor time only ever grows, the program's own part and the kernel's each for itself, also while other threads work.
import os, resource, threading, time
CALLS = 20000
def watch(name, read):
    "reads over and over; how often one of the numbers was smaller than before"
    last = read(); back = 0
    for i in range(CALLS):
        now = read(); back += any(a < b for a, b in zip(now, last)); last = now
    print(name, 'went back', back, 'times', flush=True)
def used(who): return lambda: resource.getrusage(who)[:2]
def both(): t = os.times(); return t.user, t.system
def rows(p): return lambda: tuple(int(x) for x in open(p).read().rsplit(') ', 1)[1].split()[11:13])
def all_(title):
    watch(title + ', the program', used(resource.RUSAGE_SELF)); watch(title + ', the thread', used(resource.RUSAGE_THREAD)); watch(title + ', times', both)
all_('alone')
end = False
def spin():
    while not end: pass
def call():
    while not end: os.getppid()
def nap():
    while not end: time.sleep(.0002)
l = [threading.Thread(target=f) for f in (spin, call, nap)]
for t in l: t.start()
all_('with three more')
end = True
for t in l: t.join()
# programs of their own, so nobody waits for Python's lock: seen from outside
kids = []; end = False
for f in (spin, call, nap):
    p = os.fork()
    if p == 0:
        threading.Thread(target=f, daemon=True).start(); f(); os._exit(0)
    kids.append(p)
CALLS = 3000
for p, n in zip(kids, ('works', 'calls', 'sleeps')): watch('one that ' + n, rows(f'/proc/{p}/stat'))
for p in kids: os.kill(p, 9); os.waitpid(p, 0)
watch('those that ended', used(resource.RUSAGE_CHILDREN))
