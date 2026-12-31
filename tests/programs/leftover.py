# twice in the same memory: started again without a new machine's empty memory, no program finds what the run before left there
import ctypes, mmap, os
c = ctypes.CDLL(None); MB = 1 << 20; empty = bytes(MB)
def look(name, n, advice):
    m = mmap.mmap(-1, n * MB + 2 * MB); a = ctypes.addressof(ctypes.c_char.from_buffer(m)); at = -a % (2 * MB)
    c.madvise(ctypes.c_void_p(a + at), ctypes.c_size_t(n * MB), advice)
    old = sum(m[at + i * MB:at + i * MB + MB] != empty for i in range(n))
    # the first touch is a write: the rest of its page is empty, too
    for i in range(n): m[at + i * MB:at + i * MB + MB] = b'\xcc' * MB
    print(name, 'pieces of 1 MB that were not empty:', old, flush=True); return m
keep = [look('small pages', 250, 15), look('large pages', 250, 14)]
m = mmap.mmap(-1, 64 * MB); m.madvise(15); bad = 0
for i in range(0, 64 * MB, 4096): m[i] = 1; bad += m[i + 1:i + 4096] != empty[1:4096]
print('small pages whose first touch was a write:', bad)
p = os.fork()
if p == 0: os._exit(0 if keep[0][3 * MB] == 0xcc else 1)
print('a child sees its parent\'s', os.waitstatus_to_exitcode(os.waitpid(p, 0)[1]))
