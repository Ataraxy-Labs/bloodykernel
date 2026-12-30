# What a program's memory shows right after its parts were laid out, by several at once. Two parts may share a page of memory: the later one lies there, with its own page of the file.
# And while one thread lays out a file as the loader does, another puts plain memory in the same place: whatever is there in the end shows only what belongs there. It takes `--cpus 4` to say much
import ctypes, os, struct, tempfile, threading, time
c = ctypes.CDLL(None); P = 4096; D = tempfile.mkdtemp(dir='/var/tmp')
c.mmap.restype = ctypes.c_void_p; c.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
def four(f):
    r, w = os.pipe(); l = []
    for j in range(4):
        p = os.fork()
        if p == 0:
            try: v = f()
            except BaseException as e: v = 'raised %r' % e
            os.write(w, b'%s\n' % str(v).encode()); os._exit(0)
        l.append(p)
    os.close(w); [os.waitpid(p, 0) for p in l]; b = b''
    while x := os.read(r, 4096): b += x
    os.close(r); return ' '.join(b.decode().split('\n')[:-1])

def end(code): return b'\xbf' + struct.pack('<I', code) + b'\xb8\xe7\0\0\0\x0f\5' # exit_group
# part 1 is the first page and a half of the file at 0x400000. Part 2 begins in the second page of memory with page 3 of the file. Page 1 of the file, which must not be there, ends with 9
def make(name, rights, more):
    n = 0x700 + more * P; parts = [(4, 0, 0x400000, 0x1800), (rights, 0x3900, 0x401900, n)]
    f = b'\x7fELF\2\1\1' + bytes(9) + struct.pack('<HHIQQQIHHHHHH', 2, 62, 1, 0x401900, 64, 0, 0, 64, 56, 2, 0, 0, 0) + b''.join(struct.pack('<IIQQQQQQ', 1, r, o, a, a, s, s, P) for r, o, a, s in parts)
    f = (f.ljust(0x1900, b'\0') + end(9)).ljust(0x3900, b'\0')
    # looks at a word of its own part: 42 if it is there, else 7
    f += (b'\x8b\x05' + struct.pack('<i', 0xfa) + b'\x3d' + struct.pack('<I', 0x1234567) + b'\x75\x0c' + end(42) + end(7)).ljust(0x100, b'\xcc') + struct.pack('<I', 0x1234567)
    open(name, 'wb').write(f.ljust(0x3900 + n, b'\0')); os.chmod(name, 0o755)
for what, rights, more in ('to run', 5, 0), ('to write as well', 7, 0), ('long', 7, 12):
    make(D + '/p', rights, more)
    def run():
        ends = set()
        for _ in range(100): ends.add(os.waitstatus_to_exitcode(os.waitpid(os.posix_spawn(D + '/p', ['p'], {}), 0)[1]))
        return sorted(ends)
    print('a later part', what, four(run), flush=True)

N = 64; lib = D + '/lib'; open(lib, 'wb').write(b''.join(struct.pack('<QQ', 0x5a5a5a5a, i) + bytes(P - 16) for i in range(N)))
f = os.open(lib, os.O_RDONLY); os.pread(f, N * P, 0)
def play():
    X = c.mmap(None, N * P, 0, 0x22, -1, 0); go = threading.Barrier(2); over = []; wrong = 0; stop = time.time() + 15
    def other():
        while 1:
            go.wait()
            if over: return
            for _ in range(6): c.mmap(X, N * P, 3, 0x32, -1, 0)
            go.wait()
    t = threading.Thread(target=other); t.start()
    while time.time() < stop:
        go.wait()
        for _ in range(4): c.mmap(X, N * P, 1, 0x812, f, 0)
        go.wait()
        # now nobody changes anything
        file = any(lib in l and int(l.split('-')[0], 16) <= X < int(l.split('-')[1].split()[0], 16) for l in open('/proc/self/maps'))
        b = ctypes.string_at(X, N * P); wrong += sum(struct.unpack_from('<QQ', b, i * P) != ((0x5a5a5a5a, i) if file else (0, 0)) for i in range(N))
    over.append(1); go.wait(); t.join(); return wrong
print('pages that belong to somebody else', four(play), flush=True)
