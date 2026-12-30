# The two lowest bits of the stack segment register after a call: 3 in every program, but AMD's sysret does not set them itself. Then a second thread that is interrupted while it runs between two calls.
# It says something only with `--cpus 2` or more, on an AMD processor
import ctypes, mmap, threading
def code(b): m = mmap.mmap(-1, 4096, prot=7); m.write(b); code.kept.append(m); return ctypes.addressof(ctypes.c_char.from_buffer(m))
code.kept = []
look = ctypes.CFUNCTYPE(ctypes.c_uint)(code(bytes.fromhex('b818000000 0f05 31c0 8cd0 c3'))) # sched_yield, then SS
print('after a call', look() & 3, flush=True)
# sched_yield and a thousand turns of nothing, until the word it was given is not 0
spin = ctypes.CFUNCTYPE(ctypes.c_uint, ctypes.c_void_p)(code(bytes.fromhex('53 4889fb b818000000 0f05 b9e8030000 ffc9 75fc 833b00 74eb 5b c3')))
end = ctypes.c_uint(0); t = threading.Thread(target=spin, args=(ctypes.addressof(end),)); t.start()
# a page given back has to be forgotten by the other processor, which is asked by an interrupt each time
for i in range(20000):
    m = mmap.mmap(-1, 4096); m[0] = 1; m.close()
end.value = 1; t.join(); print('interrupted 20000 times, and still', look() & 3)
