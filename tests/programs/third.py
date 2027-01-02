"""A page is mapped anew by one thread while a second writes to it and a third reads it. Once the second has written to the new page, the third must not see the old one any more. Prints what must be equal on Linux."""
import ctypes, mmap, os, threading, time
L = ctypes.CDLL(None, use_errno=True); M = L.mmap; M.restype = ctypes.c_void_p; M.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
PG = 4096; V = ctypes.c_uint64; cpus = sorted(os.sched_getaffinity(0)); code = mmap.mmap(-1, PG, prot=7)
# writes: inc rax; mov [rdi], rax; mov [rsi], rax; cmp byte [rcx], 0; je; ret. The page first, then the word that tells of it
code.write(bytes.fromhex("48ffc0" "488907" "488906" "803900" "74f2" "c3").ljust(64, b"\xcc"))
# reads: mov rax, [rsi]; mov r9, [rdi]; inc qword [rdx+8]; test r9, r9; jz on; cmp r9, rax; jae on; inc qword [rdx]; on: cmp byte [rcx], 0; je; ret. The word first, then the page: less than the word says, but not empty, is the old page
code.write(bytes.fromhex("488b06" "4c8b0f" "48ff4208" "4d85c9" "7408" "4939c1" "7303" "48ff02" "803900" "74e4" "c3"))
at = ctypes.addressof(ctypes.c_char.from_buffer(code)); T = ctypes.CFUNCTYPE(None, *[ctypes.c_void_p] * 4)
def one(name, change):
    page = M(None, PG, 3, 0x22, -1, 0); word = V(); old = (V * 2)(); stop = ctypes.c_uint8()
    def run(code_, cpu): os.sched_setaffinity(0, {cpu}); T(code_)(page, ctypes.addressof(word), ctypes.addressof(old), ctypes.addressof(stop))
    ths = [threading.Thread(target=run, args=(at, cpus[1 % len(cpus)])), threading.Thread(target=run, args=(at + 64, cpus[2 % len(cpus)]))]
    for t in ths: t.start()
    os.sched_setaffinity(0, {cpus[0]}); n = 0; until = time.time() + 4
    while n < 2000 or time.time() < until: change(page, n); n += 1
    stop.value = 1
    for t in ths: t.join()
    print(name, "ok" if old[0] == 0 else f"BAD {old[0]} of {old[1]} looks, {n} times", "looked" if old[1] > 1000 else "hardly looked", flush=True)
one("memory mapped over it:", lambda p, n: M(p, PG, 3, 0x32, -1, 0))
one("memory mapped over it, filled at once:", lambda p, n: M(p, PG, 3, 0x8032, -1, 0))
R = L.mremap; R.restype = ctypes.c_void_p; R.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_int, ctypes.c_void_p]
def moved(p, n): a = M(None, PG, 3, 0x8022, -1, 0); R(a, PG, PG, 3, p)
one("another page moved there:", moved)
print("end")
