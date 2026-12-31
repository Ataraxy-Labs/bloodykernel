# Hundreds of threads sleep, each until a time of its own: none comes early, late or never, also when some are woken before their time and lie down again
import ctypes, random, threading, time
threading.stack_size(65536)
c = ctypes.CDLL(None, use_errno=True); sc = c.syscall
class ts(ctypes.Structure): _fields_ = [('s', ctypes.c_long), ('n', ctypes.c_long)]
now = time.monotonic; N = 400; early = []; late = []; ends = [0] * N; lock = threading.Lock()
words = (ctypes.c_uint * (N * 16))()
def word(i): return ctypes.byref(words, i * 64)
def until(end):
    t = ts(int(end), int(end % 1 * 1e9)); return sc(230, 1, 1, ctypes.byref(t), None) # clock_nanosleep
def judge(end):
    d = now() - end
    with lock:
        if d < -.000001: early.append(d)
        late.append(d)
def sleeper(i, start, plan):
    for x in plan: end = start + x; until(end); judge(end)
    ends[i] = len(plan)
def waiter(i, start, plan):
    # waits for a word with a time limit; whoever is woken before that waits on for the same time
    for x in plan:
        end = start + x
        while now() < end: # 9 | 128: until a time, not for so long
            t = ts(int(end), int(end % 1 * 1e9)); sc(202, word(i), 9 | 128, 0, ctypes.byref(t), None, ctypes.c_uint(0xffffffff))
        judge(end)
    ends[i] = len(plan)
def round_(what, f, poke):
    early.clear(); late.clear(); r = random.Random(7); start = now() + 1.5
    T = [threading.Thread(target=f, args=(i, start, sorted(r.uniform(0, 3) for _ in range(4))), daemon=True) for i in range(N)]
    r.shuffle(T)
    for t in T: t.start()
    if poke:
        while now() < start + 3:
            for i in range(0, N, 7): sc(202, word(i), 1 | 128, 9, None, None, 0)
            time.sleep(.05)
    for t in T: t.join(max(0, start + 13 - now()))
    late.sort()
    print(what, 'came', sum(ends), 'early', len(early), 'most in time', late[len(late) // 2] < .1, 'all within two seconds', late[-1] < 2)
    if __import__('os').environ.get('SAY'): print('   ms late: half %.1f, most %.1f, worst %.1f' % tuple(late[int(len(late) * q) - 1] * 1e3 for q in (.5, .99, 1)))
    ends[:] = [0] * N
round_('asleep', sleeper, 0)
round_('waiting for a word', waiter, 0)
round_('waiting for a word, some poked', waiter, 1)
