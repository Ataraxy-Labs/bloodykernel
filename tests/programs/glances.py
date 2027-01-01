# When does looking at a file move the time it was last looked at? `glances.py /dev/vda`: on that empty ext4 disk, too, whose files may go
import ctypes, mmap, os, socket, subprocess, sys, time
libc = ctypes.CDLL(None, use_errno=True)
DAY = 86400
REMOUNT, NOSUID, NOATIME, NODIRATIME, RELATIME, STRICTATIME, RDONLY = 32, 2, 1024, 2048, 1 << 21, 1 << 24, 1
def mount(what, where, kind, flags, data=None):
    if libc.mount(what, where, kind, ctypes.c_ulong(flags), data): raise OSError(ctypes.get_errno(), where)
def at(p): return os.stat(p, follow_symlinks=False).st_atime_ns
def due(p):  # the time of the look is a second before the last change
    now = time.time_ns(); os.utime(p, ns=(now - 2 * 10**9, now - 10**9), follow_symlinks=False); time.sleep(0.02)
def fresh(p):  # looked at after the last change; ctime is now, so the look has to be later still
    now = time.time_ns(); os.utime(p, ns=(now + 5 * 10**9, now - 10**9), follow_symlinks=False); time.sleep(0.02)
def say(name, p, act, ready=due):
    ready(p); a = at(p); c = os.stat(p, follow_symlinks=False).st_ctime_ns
    try: act()
    except OSError as e: print(name, "error", e.errno); return
    b = at(p); print(name, "moved" if b != a else "still", "" if os.stat(p, follow_symlinks=False).st_ctime_ns == c else "and ctime")
def opened(p, act, flags=os.O_RDONLY):
    fd = os.open(p, flags)
    try: act(fd)
    finally: os.close(fd)
def mapped(fd, touch=True):
    m = mmap.mmap(fd, 4096, mmap.MAP_SHARED, mmap.PROT_READ)
    if touch: m[0]
    m.close()
def sent(fd):
    a, b = socket.socketpair(); os.sendfile(a.fileno(), fd, 0, 100); a.close(); b.close()
def spliced(fd):
    r, w = os.pipe(); os.splice(fd, w, 100); os.close(r); os.close(w)
def ranged(fd):
    o = os.open("out", os.O_WRONLY | os.O_CREAT); os.copy_file_range(fd, o, 100); os.close(o)
def all_of(d):
    os.makedirs(d, exist_ok=True); os.chdir(d)
    open("f", "wb").write(b"x" * 9000); open("none", "wb").close(); os.makedirs("dir", exist_ok=True); open("dir/a", "w").close()
    open("prog", "w").write("#!/bin/sh\nexit 0\n"); os.chmod("prog", 0o755)
    if not os.path.islink("link"): os.symlink("f", "link")
    say("read", "f", lambda: opened("f", lambda fd: os.read(fd, 10)))
    say("read, looked at later than changed", "f", lambda: opened("f", lambda fd: os.read(fd, 10)), fresh)
    def old(p): now = time.time_ns(); os.utime(p, ns=(now - 2 * DAY * 10**9, now - 3 * DAY * 10**9)); time.sleep(0.02)
    say("read, a day old", "f", lambda: opened("f", lambda fd: os.read(fd, 10)), old)
    say("read of nothing asked", "f", lambda: opened("f", lambda fd: os.read(fd, 0)))
    say("read at the end", "f", lambda: opened("f", lambda fd: os.pread(fd, 10, 9000)))
    say("read past the end", "f", lambda: opened("f", lambda fd: os.pread(fd, 10, 90000)))
    say("read of an empty file", "none", lambda: opened("none", lambda fd: os.read(fd, 10)))
    def bad(fd):
        if libc.read(fd, ctypes.c_void_p(8), 10) != -1: print("no fault?")
    say("read to nowhere", "f", lambda: opened("f", bad))
    say("pread", "f", lambda: opened("f", lambda fd: os.pread(fd, 10, 5000)))
    say("readv", "f", lambda: opened("f", lambda fd: os.readv(fd, [bytearray(5), bytearray(9)])))
    say("preadv", "f", lambda: opened("f", lambda fd: os.preadv(fd, [bytearray(5), bytearray(9)], 3)))
    say("read unseen", "f", lambda: opened("f", lambda fd: os.read(fd, 10), os.O_RDONLY | os.O_NOATIME))
    say("open alone", "f", lambda: opened("f", lambda fd: None))
    say("seek", "f", lambda: opened("f", lambda fd: os.lseek(fd, 5, 0)))
    say("map", "f", lambda: opened("f", lambda fd: mapped(fd, False)))
    say("map and touch", "f", lambda: opened("f", mapped))
    say("map unseen", "f", lambda: opened("f", mapped, os.O_RDONLY | os.O_NOATIME))
    say("sendfile", "f", lambda: opened("f", sent))
    say("splice", "f", lambda: opened("f", spliced))
    say("copy_file_range", "f", lambda: opened("f", ranged))
    say("write", "f", lambda: opened("f", lambda fd: os.pwrite(fd, b"y", 0), os.O_WRONLY))
    say("list a folder", "dir", lambda: os.listdir("dir"))
    say("pass through a folder", "dir", lambda: os.stat("dir/a"))
    say("read a link", "link", lambda: os.readlink("link"))
    say("follow a link", "link", lambda: os.stat("link"))
    say("run", "prog", lambda: subprocess.run([os.getcwd() + "/prog"], check=True))
    # through a file that stays open, time and again: only the first look after a change counts
    fd = os.open("f", os.O_RDWR); seen = []
    for k in range(3):
        due("f"); times = [at("f")]
        for _ in range(4): os.pread(fd, 10, 0); time.sleep(0.01); times.append(at("f"))
        seen.append([int(x != y) for x, y in zip(times, times[1:])])
    print("four looks after each change", seen)
    seen = []
    for k in range(3):
        time.sleep(0.01); os.pwrite(fd, b"z", 0); time.sleep(0.01); a = at("f"); os.pread(fd, 10, 0); b = os.fstat(fd).st_atime_ns; seen.append(int(a != b))
    print("a look after each write", seen); os.close(fd)
def on(name, flags, where):
    print("--", name); os.makedirs(where, exist_ok=True); mount(b"none", where.encode(), b"tmpfs", flags); all_of(where + "/t"); os.chdir("/")
on("plain", 0, "/tmp/g1"); on("noatime", NOATIME, "/tmp/g2"); on("strictatime", STRICTATIME, "/tmp/g3"); on("nodiratime", NODIRATIME, "/tmp/g4"); on("strictatime, nodiratime", STRICTATIME | NODIRATIME, "/tmp/g5")
print("-- read only"); os.chdir("/tmp/g1/t"); due("f"); due("link"); due("dir"); x = [at("f"), at("link"), at("dir")]
mount(b"none", b"/tmp/g1", b"tmpfs", REMOUNT | RDONLY)
open("f").read(1); os.readlink("link"); os.listdir("dir"); print([int(p != q) for p, q in zip(x, [at("f"), at("link"), at("dir")])])
# an overlay: what is below has no time of its own for it, what is on top has
print("-- overlay"); os.chdir("/"); o = "/tmp/g6"; os.makedirs(o); mount(b"none", o.encode(), b"tmpfs", 0)
for d in "low", "low/dir", "up", "work", "all": os.mkdir(o + "/" + d)
for p in "low/f", "low/g", "low/dir/a": open(o + "/" + p, "wb").write(b"x" * 9000)
os.symlink("f", o + "/low/link")
for p in "f", "g", "dir", "link": due(o + "/low/" + p)
mount(b"none", (o + "/all").encode(), b"overlay", 0, f"lowerdir={o}/low,upperdir={o}/up,workdir={o}/work".encode()); os.chdir(o + "/all")
def both(name, p, act): a = at(p), at(o + "/low/" + p); act(); print(name, [int(x != y) for x, y in zip(a, (at(p), at(o + "/low/" + p)))])
for k in range(2): both("read below", "f", lambda: open("f", "rb").read(5))
both("list below", "dir", lambda: os.listdir("dir")); both("read a link below", "link", lambda: os.readlink("link")); both("follow a link below", "link", lambda: os.stat("link"))
open("g", "ab").write(b"y"); time.sleep(0.02); both("read a copy on top", "g", lambda: open("g", "rb").read(5))
open("new", "wb").write(b"z" * 5000); say("read a new one", "new", lambda: opened("new", lambda fd: os.read(fd, 10)))
os.chdir("/")
if len(sys.argv) > 1:
    c = "/tmp/disk"; os.makedirs(c); mount(sys.argv[1].encode(), c.encode(), b"ext4", 0); print("-- a disk"); all_of(c + "/t"); os.chdir("/")
    os.mkdir(c + "/big"); N = 1500; t = c + "/t/"
    for k in range(N): open(f"{c}/big/a name that is rather long {k:06}", "w").close()
    open(c + "/asleep", "wb").write(b"q" * 5000)
    def anew(): assert libc.umount2(c.encode(), 0) == 0; mount(sys.argv[1].encode(), c.encode(), b"ext4", 0)
    for p in "f", "dir", "link": due(t + p)
    due(c + "/big"); due(c + "/asleep"); slept = at(c + "/asleep"); anew()
    # only looked at, then away with it
    was = [at(x) for x in (t + "f", t + "dir", t + "link", c + "/big")]; names = sorted(os.listdir(c + "/big")); os.listdir(t + "dir"); open(t + "f").read(1); os.readlink(t + "link")
    now = [at(x) for x in (t + "f", t + "dir", t + "link", c + "/big")]; anew()
    print("moved", [int(x != y) for x, y in zip(was, now)], "kept", now == [at(x) for x in (t + "f", t + "dir", t + "link", c + "/big")], "names", names == sorted(os.listdir(c + "/big")) and len(names) == N, "the other still", at(c + "/asleep") == slept)
    # looked at, and changed before the disk heard of the look
    due(c + "/big"); os.listdir(c + "/big"); os.unlink(c + "/big/" + names[7]); open(c + "/big/one more", "w").close(); due(t + "f"); open(t + "f").read(1); open(t + "f", "ab").write(b"w" * 9000); s = os.stat(t + "f"); anew()
    left = os.listdir(c + "/big"); print("changed after a look:", len(left) == N and "one more" in left and names[7] not in left, os.stat(t + "f").st_size == s.st_size, os.stat(t + "f").st_atime_ns == s.st_atime_ns, os.stat(t + "f").st_mtime_ns == s.st_mtime_ns)
    due(t + "f"); fd = os.open(t + "f", os.O_RDWR); os.read(fd, 1); os.fdatasync(fd); os.fsync(fd); a = os.fstat(fd).st_atime_ns; os.close(fd); anew(); print("fsync after a look:", at(t + "f") == a)
