// fuzz.c: random system calls that can be repeated. run.py builds it, starts it as the first program of a machine and compares what two kernels answer.
//   fuzz seq AREA FIRST COUNT CALLS [say]   COUNT sequences of CALLS calls, each by one process (and children it waits for); a line with a sum for each, or with `say` every call
//   fuzz cut AREA SEED CALLS LAST KEEP      the same sequence again and again, each time with fewer of the calls in KEEP (hexadecimal, a bit for a call); what call LAST answered
//   fuzz one AREA SEED CALLS KEEP           only the calls in KEEP, every one told
//   fuzz storm AREA SEED ROUNDS MS          many processes and threads at once; only that the machine lives and gives its memory back is looked at
//   fuzz pairs SEED COUNT                   programs that work together and must come to a known end
// What a call is asked depends on the seed and on its place in the sequence only, never on an answer: so calls can be left out and the others stay what they were.
#define _GNU_SOURCE
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <ftw.h>
#include <limits.h>
#include <linux/futex.h>
#include <linux/falloc.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <poll.h>
#include <pthread.h>
#include <sched.h>
#include <signal.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/epoll.h>
#include <sys/eventfd.h>
#include <sys/inotify.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/mount.h>
#include <sys/prctl.h>
#include <sys/reboot.h>
#include <sys/resource.h>
#include <sys/signalfd.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/statfs.h>
#include <sys/syscall.h>
#include <sys/time.h>
#include <sys/timerfd.h>
#include <sys/times.h>
#include <sys/uio.h>
#include <sys/un.h>
#include <sys/wait.h>
#include <sys/xattr.h>
#include <termios.h>
#include <time.h>
#include <ucontext.h>
#include <unistd.h>
#include <setjmp.h>
typedef unsigned long u; typedef unsigned char b;
#define PG 4096ul
#define RT1 36 // two of the signals that wait in a row; the C library keeps the first ones
#define RT2 37
#define N(a) (sizeof(a) / sizeof *(a))

// ---- chance: each call has a row of numbers of its own
static __thread u rs;
static u mix(u x) { x += 0x9e3779b97f4a7c15ul; x = (x ^ x >> 30) * 0xbf58476d1ce4e5b9ul; x = (x ^ x >> 27) * 0x94d049bb133111ebul; return x ^ x >> 31; }
static u rnd(void) { rs += 0x9e3779b97f4a7c15ul; u x = rs; x = (x ^ x >> 30) * 0xbf58476d1ce4e5b9ul; x = (x ^ x >> 27) * 0x94d049bb133111ebul; return x ^ x >> 31; }
static u to(u n) { return rnd() % n; }        // 0 to n-1
static int in(u n) { return to(n) == 0; }     // one time in n
#define ONE(...) ({ static const long _t[] = {__VA_ARGS__}; _t[to(N(_t))]; })
#define SOME(...) ({ static const long _t[] = {__VA_ARGS__}; long _f = 0; for (u _i = 0; _i < N(_t); _i++) if (in(4)) _f |= _t[_i]; _f; }) // flags, each now and then

// ---- the places: all at fixed addresses, so that they are called the same on both kernels
#define ARENA 0x20000000ul   // memory the sequence maps and unmaps
#define APAGES 48ul
#define OUT 0x30000000ul     // where answers go; painted before each call, looked at after it
#define OUTN (32 * PG)
#define IN 0x31000000ul      // what is written, never changed
#define INN (32 * PG)
#define EDGE 0x32000000ul    // one page that is there, followed by one that is not
#define LOG 0x40000000ul     // shared with the children, and with a program started in one
#define LOGN (4ul << 20)
struct log { volatile u n; volatile int at, code; char t[]; };
#define L ((struct log *)LOG)
static int logging, storm, me_root, on_disk; static const char *home;
static u keep[64]; static int keeping; static int ncalls; static u seed; static int area;

static void put(const char *f, ...) {
  if (!logging) return;
  va_list v; va_start(v, f); u n = L->n; if (n + 4096 < LOGN - 64) { int k = vsnprintf(L->t + n, 4000, f, v); L->n = n + (k > 3999 ? 3999 : k); } va_end(v);
}
static u sum(const void *p, u n) { const b *s = p; u h = 0xcbf29ce484222325ul; while (n >= 8) { u x; memcpy(&x, s, 8); h = (h ^ x) * 0x100000001b3ul; h ^= h >> 29; s += 8; n -= 8; } while (n--) h = (h ^ *s++) * 0x100000001b3ul; return h ^ h >> 32; }
static u textsum(const char *s) { return sum(s, strlen(s)); }

// ---- signals: every one is written down where it arrives
static volatile int hits; static volatile struct { int no, code, val; } hit[64];
static __thread sigjmp_buf back; static __thread volatile int touching; static __thread volatile int why_no, why_code; static __thread volatile u why_at;
static void on_sig(int s, siginfo_t *i, void *c) {
  if ((s == SIGSEGV || s == SIGBUS) && touching && i->si_code > 0) { why_no = s; why_code = i->si_code; why_at = (u)i->si_addr; siglongjmp(back, 1); }
  if (s == SIGALRM) return;
  if ((s == SIGSEGV || s == SIGBUS || s == SIGILL || s == SIGFPE) && i->si_code > 0 && i->si_code != SI_USER) { put("DIED of %d code %d at %lx\n", s, i->si_code, (u)i->si_addr); _exit(120); }
  int k = __atomic_fetch_add(&hits, 1, __ATOMIC_SEQ_CST); if (k < 64) { hit[k].no = s; hit[k].code = i->si_code; hit[k].val = i->si_code == SI_QUEUE || i->si_code == SI_TIMER ? i->si_int : 0; }
}
static void told(void) { // the signals since the last call
  int n = hits; if (n > 64) n = 64;
  for (int k = 0; k < n; k++) put(" {%d:%d:%d}", hit[k].no, hit[k].code, hit[k].val);
  hits = 0;
}
// a call that would wait for ever comes back with EINTR; that it waited is an answer, too
static void alarm_on(void) { struct itimerval t = {{0, 60000}, {0, 60000}}; setitimer(ITIMER_REAL, &t, 0); }
static void alarm_off(void) { struct itimerval t = {{0, 0}, {0, 0}}; setitimer(ITIMER_REAL, &t, 0); }

// ---- one call: its name, how its arguments and its answer are told
// how: a letter for each argument (d number, x flags, p pointer, s text, - not told), then '=' and for the answer: d as it is, ? only whether it worked, p a pid; 'w' in front: it may wait
static char pids_n; static int pids[32];
static int pidname(int p) { if (p <= 0) return p; for (int k = 0; k < pids_n; k++) if (pids[k] == p) return 1000 + k; if (pids_n < 32) { pids[(int)pids_n] = p; return 1000 + pids_n++; } return 1999; }
static void ptr(u v) {
  if (v >= ARENA && v < ARENA + APAGES * PG) put("M+%lx", v - ARENA); else if (v >= OUT && v < OUT + OUTN) put("O+%lx", v - OUT); else if (v >= IN && v < IN + INN) put("I+%lx", v - IN);
  else if (v >= EDGE && v < EDGE + 2 * PG) put("E+%lx", v - EDGE); else if (v < 4096 || (long)v < 0 || v >> 47) put("%lx", v); else put("&");
}
static __thread int err;
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec / 1e9; }
static long sys(const char *how, const char *name, int nr, long a, long c, long d, long e, long f, long g) {
  int wait = *how == 'w'; if (wait) how++;
  if (logging) {
    long v[6] = {a, c, d, e, f, g}; put("%s(", name); int k = 0;
    for (; *how && *how != '='; how++, k++) { if (k) put(", "); if (*how == 'd') put("%ld", v[k]); else if (*how == 'x') put("%lx", v[k]); else if (*how == 'p') ptr(v[k]); else if (*how == 'P') put("%d", pidname(v[k])); else if (*how == 's') { u q = v[k]; if (q < 4096 || q >> 47 || q == ARENA - 8 || (q >= EDGE + PG && q < EDGE + 2 * PG)) put("%lx", q); else if (strnlen((char *)q, 60) >= 60) put("LONG%lu", strlen((char *)q)); else put("\"%s\"", (char *)q); } else put("*"); }
    put(") ");
  }
  if (wait && !storm) alarm_on();
  double t0 = storm ? now() : 0; errno = 0; long r = syscall(nr, a, c, d, e, f, g); err = r == -1 ? errno : 0;
  if (storm && now() - t0 > 1 && L->n < LOGN - 4096) { char t[200]; int k = snprintf(t, 200, "SLOW from %.1f to %.1f: %s(%lx, %lx, %lx, %lx, %lx, %lx) = %ld E%d\n", t0, now(), name, a, c, d, e, f, g, r, err); memcpy(L->t + __atomic_fetch_add(&L->n, k, __ATOMIC_SEQ_CST), t, k); }
  if (wait && !storm) alarm_off();
  if (logging) { char h = *how == '=' ? how[1] : 'd'; if (err) put("= E%d", err); else if (h == 'd') put("= %ld", r); else if (h == '?') put("= ok"); else if (h == 'p') put("= P%d", pidname(r)); told(); }
  return err ? -err : r;
}
#define S6(how, n, a, c, d, e, f, g, ...) sys(how, #n, SYS_##n, (long)(a), (long)(c), (long)(d), (long)(e), (long)(f), (long)(g))
#define S(how, n, ...) S6(how, n, __VA_ARGS__, 0, 0, 0, 0, 0, 0)
static void paint(u n) { if (logging) memset((void *)OUT, 0xa5, n > OUTN ? OUTN : n); }
// what the answer area holds now: the painted rest is part of it, so a byte too many shows
static void seen(u n) { if (logging) { if (n > OUTN) n = OUTN; u k = n; while (k && ((b *)OUT)[k - 1] == 0xa5) k--; put(" [%lu %08lx", k, sum((void *)OUT, k) & 0xffffffff); if (k && k <= 16) { put(" "); for (u i = 0; i < k; i++) put("%02x", ((b *)OUT)[i]); } put("]"); } }

// ---- arguments
static u len(void) { switch (to(24)) { case 0: return 0; case 1: return 0x7ffff000; case 2: return -1; case 3: return 1ul << 40; case 4: return OUTN; default: break; } return in(2) ? (u)ONE(1, 2, 7, 8, 9, 100, 511, 512, 513, 4095, 4096, 4097, 8191, 8192, 8193, 12288, 16384, 20000, 65535, 65536) : to(9000); }
static u slen(void) { return in(3) ? (u)ONE(0, 1, 2, 7, 8, 9, 511, 512, 4095, 4096, 4097, 8192, 12288, 65536) : to(6000); } // short enough to be right
static long off(void) { switch (to(30)) { case 0: return -1; case 1: return LONG_MIN; case 2: return LONG_MAX; case 3: return 1l << 31; case 4: return (1l << 32) + 5; case 5: return LONG_MAX - 4095; default: break; } return in(2) ? ONE(0, 0, 0, 1, 511, 512, 4095, 4096, 4097, 8192, 8191, 12288, 16384, 65536, 100000) : (long)to(20000); }
static long soff(void) { return in(2) ? ONE(0, 0, 0, 1, 511, 512, 4095, 4096, 4097, 8192, 8191, 12288, 16384, 65536) : (long)to(20000); }
static u badptr(void) { return ONE(0, 8, -1, -4096, 0x800000000000, 0xffff888000000000, 0x7ffffffff000, 0xffffffff81000000, ARENA - 8, EDGE + PG, EDGE + 2 * PG - 1); }
static u dst(u n) { if (in(30)) return badptr(); if (in(25)) return EDGE + PG - to(n < 64 ? n + 1 : 64); if (area == 1 && in(3)) return ARENA + to(APAGES) * PG + (in(2) ? to(PG) : 0); return OUT + (in(3) ? to(64) : 0); }
static u src(u n) { if (in(30)) return badptr(); if (in(25)) return EDGE + PG - to(n < 64 ? n + 1 : 64); if (area == 1 && in(3)) return ARENA + to(APAGES) * PG + (in(2) ? to(PG) : 0); return IN + (in(2) ? to(8000) : 0); }
static int fd(void) { switch (to(40)) { case 0: return -1; case 1: return 77; case 2: return AT_FDCWD; case 3: return INT_MAX; case 4: return 0; default: return 3 + to(in(3) ? 10 : 4); } }
static char longname[300], longpath[5000];
static const char *name(void) {
  static const char *n[] = {"a", "a", "a", "b", "b", "b", "c", "d", "d", "d/a", "d/b", "d/a", "e", "e/d", "e/d/a", "s", "t", "d/s", "p", "a/x", "nope/x", "", ".", "..", "/", "d/", "a/", "d/../a", "./b", "s/", "d/.", "d/..", "//", "e/.."};
  if (in(60)) return (char *)badptr(); if (in(50)) return longname; if (in(80)) return longname + 1; if (in(80)) return longpath; return n[to(in(3) ? N(n) : 15)];
}
static struct iovec iov[12];
static int iovs(int out, u *all) { int n = to(6); *all = 0; u at = out ? OUT : IN; for (int k = 0; k < n; k++) { u l = in(20) ? (u)ONE(-1, LONG_MAX, 0) : in(4) ? 0 : slen() % 9000; iov[k] = (struct iovec){(void *)(in(30) ? badptr() : at), l}; if (l < 9000) at += l, *all += l; } return in(40) ? (int)ONE(-1, 1025, 0) : n; }
static void iovtold(int n) { if (n < 0 || n > 6) return; put(" iov"); for (int k = 0; k < n; k++) { put(" "); ptr((u)iov[k].iov_base); put(":%lx", iov[k].iov_len); } }

static void say_stat(struct stat *s) { put(" <%o n%lu %u:%u s%ld>", s->st_mode, S_ISDIR(s->st_mode) ? 0ul : (u)s->st_nlink, s->st_uid, s->st_gid, S_ISDIR(s->st_mode) ? 0l : (long)s->st_size); }

// ---- files
static int oflags(void) { return (int)(ONE(O_RDONLY, O_WRONLY, O_RDWR, O_RDWR, O_RDWR) | (in(2) ? O_CREAT : 0) | SOME(O_EXCL, O_TRUNC, O_APPEND, O_NONBLOCK, O_CLOEXEC) | (in(5) ? SOME(O_DIRECTORY, O_NOFOLLOW, O_PATH, O_SYNC, O_NOATIME, O_DSYNC, O_NOCTTY) : 0) | (in(25) ? O_TMPFILE : 0)); }
static int mode(void) { return (int)ONE(0644, 0600, 0777, 0755, 0, 0400, 0200, 04755, 02775, 01777, 0100644, 0444); }
static void f_open(void) { const char *p = name(); int f = oflags(), m = mode(); if (in(4)) { int d = in(3) ? fd() : AT_FDCWD; S("wdsxd=d", openat, d, p, f, m); } else S("wsxd=d", open, p, f, m); }
static void f_make(void) { static const char *n[] = {"a", "b", "c", "d/a"}; S("sxx=d", open, n[to(4)], O_RDWR | O_CREAT, 0644); }
static void f_close(void) { S("d=d", close, fd()); }
static void f_dup(void) { int f = fd(); switch (to(4)) { case 0: S("d=d", dup, f); break; case 1: S("dd=d", dup2, f, in(8) ? fd() : 3 + (int)to(14)); break; case 2: S("ddx=d", dup3, f, in(8) ? fd() : 3 + (int)to(14), in(4) ? (long)rnd() : in(2) ? O_CLOEXEC : 0); break; default: S("ddd=d", fcntl, f, ONE(F_DUPFD, F_DUPFD_CLOEXEC), ONE(0, 5, 12, -1, 1 << 30)); } }
static void f_read(void) { u n = len(), d = dst(n); int f = fd(); paint(n < OUTN ? n + 128 : OUTN); if (in(2)) S("wdpx=d", read, f, d, n); else S("wdpxx=d", pread64, f, d, n, off()); seen(n < OUTN ? n + 128 : OUTN); }
static void f_write(void) { u n = in(8) ? len() : slen(), s = src(n); int f = fd(); if (s >= IN && s < IN + INN && n > INN && n < 0x7fffffff) n = slen(); if (in(2)) S("wdpx=d", write, f, s, n); else S("wdpxx=d", pwrite64, f, s, n, in(6) ? off() : soff()); }
static void f_readv(void) { u all; int n = iovs(1, &all), f = fd(); paint(all + 128); iovtold(n); switch (to(3)) { case 0: S("wdpd=d", readv, f, iov, n); break; case 1: S("wdpdx=d", preadv, f, iov, n, off()); break; default: S("wdpdxxx=d", preadv2, f, iov, n, in(4) ? -1 : off(), 0, in(3) ? SOME(1, 2, 4, 8, 16, 32, 64) : 0); } seen(all + 128); }
static void f_writev(void) { u all; int n = iovs(0, &all), f = fd(); iovtold(n); switch (to(3)) { case 0: S("wdpd=d", writev, f, iov, n); break; case 1: S("wdpdx=d", pwritev, f, iov, n, soff()); break; default: S("wdpdxxx=d", pwritev2, f, iov, n, in(4) ? -1 : soff(), 0, in(3) ? SOME(1, 2, 4, 8, 16, 32) : 0); } }
static void f_seek(void) { S("dxd=d", lseek, fd(), off(), in(12) ? (int)ONE(-1, 5, 9) : (int)to(5)); }
static void f_trunc(void) { long l = in(5) ? off() : soff(); if (on_disk && l > 1 << 20) l = 5000; if (in(2)) S("sx=d", truncate, name(), l); else S("dx=d", ftruncate, fd(), l); }
static void f_falloc(void) { long o = in(8) ? off() : soff(), l = in(10) ? off() : soff(); if (o + l > 4 << 20 && o > 0 && l > 0) l = 4096; int m = in(3) ? 0 : (int)ONE(1, 3, 0x10, 0x11, 8, 0x20, 2, 0x40, 0x41, 0x80, -1); if (in(2)) o &= -4096l, l &= -4096l; S("dxxx=d", fallocate, fd(), m, o, l); }
static void f_rename(void) { const char *x = name(), *y = name(); switch (to(3)) { case 0: S("ss=d", rename, x, y); break; case 1: S("dsds=d", renameat, AT_FDCWD, x, in(4) ? fd() : AT_FDCWD, y); break; default: S("dsdsx=d", renameat2, AT_FDCWD, x, AT_FDCWD, y, ONE(0, 1, 2, 2, 3, 4, 8)); } }
static void f_link(void) { const char *x = name(), *y = name(); if (in(2)) S("ss=d", link, x, y); else S("dsdsx=d", linkat, in(3) ? fd() : AT_FDCWD, in(4) ? "" : x, AT_FDCWD, y, ONE(0, AT_SYMLINK_FOLLOW, AT_EMPTY_PATH, 1)); }
static void f_symlink(void) { const char *x = in(4) ? "s" : in(3) ? "d" : name(), *y = in(2) ? "s" : in(2) ? "t" : name(); S("ss=d", symlink, x, y); }
static void f_readlink(void) { u n = in(3) ? to(8) : 200; paint(300); S("spx=d", readlink, name(), dst(n), in(20) ? (long)-1 : (long)n); seen(300); }
static void f_unlink(void) { const char *x = name(); switch (to(4)) { case 0: S("s=d", rmdir, x); break; case 1: S("dsx=d", unlinkat, in(4) ? fd() : AT_FDCWD, x, ONE(0, AT_REMOVEDIR, 1)); break; default: S("s=d", unlink, x); } }
static void f_mkdir(void) { static const char *n[] = {"d", "e", "e/d"}; S("sx=d", mkdir, in(2) ? n[to(3)] : name(), in(3) ? mode() : 0755); }
static void f_mknod(void) { S("sxd=d", mknod, in(2) ? "p" : name(), ONE(S_IFIFO | 0644, S_IFIFO | 0600, S_IFREG | 0644, 0644, S_IFSOCK | 0755, S_IFDIR | 0755, S_IFLNK | 0777, 0170644), 0); }
static void f_chmod(void) { int m = mode(); switch (to(4)) { case 0: S("sx=d", chmod, name(), m); break; case 1: S("dx=d", fchmod, fd(), m); break; case 2: S("dsx=d", fchmodat, AT_FDCWD, name(), m); break; default: sys("dsxx=d", "fchmodat2", 452, AT_FDCWD, (long)name(), m, ONE(0, AT_SYMLINK_NOFOLLOW, AT_EMPTY_PATH, 1), 0, 0); } }
static void f_chown(void) { long x = ONE(0, 1000, -1, -1, 1001, 1000), y = ONE(0, 1000, -1, 1001, 1000); switch (to(4)) { case 0: S("sdd=d", chown, name(), x, y); break; case 1: S("sdd=d", lchown, name(), x, y); break; case 2: S("ddd=d", fchown, fd(), x, y); break; default: S("dsddx=d", fchownat, fd(), in(2) ? "" : name(), x, y, ONE(0, AT_EMPTY_PATH, AT_SYMLINK_NOFOLLOW, 3)); } }
static void f_utimes(void) { static struct timespec t[2]; t[0] = (struct timespec){ONE(0, 1000, 2000000000, -5), ONE(0, 5, 999999999, UTIME_NOW, UTIME_OMIT, 1000000000, -1)}; t[1] = (struct timespec){ONE(0, 1000, 2000000000), ONE(0, 5, 999999999, UTIME_NOW, UTIME_OMIT)}; put("%ld.%ld %ld.%ld ", t[0].tv_sec, t[0].tv_nsec, t[1].tv_sec, t[1].tv_nsec); S("dspx=d", utimensat, in(3) ? fd() : AT_FDCWD, in(4) ? 0 : name(), t, ONE(0, 0, AT_SYMLINK_NOFOLLOW, AT_EMPTY_PATH, 1)); }
static void f_stat(void) {
  static struct stat s; memset(&s, 0, sizeof s); long r; switch (to(5)) { case 0: r = S("s-=d", stat, name(), &s); break; case 1: r = S("s-=d", lstat, name(), &s); break; case 2: r = S("d-=d", fstat, fd(), &s); break; case 3: r = S("ds-x=d", newfstatat, in(3) ? fd() : AT_FDCWD, name(), &s, ONE(0, AT_SYMLINK_NOFOLLOW, AT_EMPTY_PATH, 1)); break;
    default: { static struct statx x; memset(&x, 0, sizeof x); r = S("dsxx-=d", statx, in(3) ? fd() : AT_FDCWD, name(), ONE(0, AT_SYMLINK_NOFOLLOW, AT_EMPTY_PATH, 1, 0x2000, 0x4000, 0x6000), ONE(0x7ff, 0xfff, 0, 1, 0x80000000, 0x200), &x); if (!r && (x.stx_mode & S_IFMT) != S_IFDIR) put(" <%o n%u %u:%u s%llu>", x.stx_mode, x.stx_nlink, x.stx_uid, x.stx_gid, (unsigned long long)x.stx_size); return; } }
  if (r == 0 && s.st_mode) say_stat(&s);
}
static void f_access(void) { int m = in(10) ? 99 : (int)to(8); if (in(2)) S("sx=d", access, name(), m); else S("dsxx=d", faccessat2, in(3) ? fd() : AT_FDCWD, name(), m, ONE(0, AT_EACCESS, AT_SYMLINK_NOFOLLOW, AT_EMPTY_PATH, 1)); }
static void f_list(void) { // the order of names differs from file system to file system: only which ones
  int f = fd(); long n = in(5) ? (long)to(60) : 32768; paint(n + 64); long r = S("dpx=?", getdents64, f, OUT, n); u h = 0, c = 0; if (r > 0 && logging && n > 2000) { for (long o = 0; o < r;) { struct dirent64 *d = (void *)(OUT + o); h += mix(textsum(d->d_name) + d->d_type), c++; o += d->d_reclen; } put(" %lu names %08lx", c, h & 0xffffffff); }
}
static const char *xname(void) { static const char *n[] = {"user.a", "user.a", "user.b", "user.c", "trusted.a", "security.a", "user.", "user", "", "nope.a", "system.a"}; return in(40) ? (char *)badptr() : in(40) ? longname : n[to(in(2) ? 4 : N(n))]; }
static void f_xattr(void) {
  const char *x = xname(); u n = in(10) ? (u)ONE(65536, 65537, 3000) : to(100); int f = fd(); const char *p = name(); int w = to(3);
  switch (to(7)) {
    case 0: case 1: case 2: { u s = in(30) ? badptr() : IN + to(100); long fl = ONE(0, 0, 0, 1, 2, 3, 4); if (w == 0) S("sspdx=d", setxattr, p, x, s, n, fl); else if (w == 1) S("dspdx=d", fsetxattr, f, x, s, n, fl); else S("sspdx=d", lsetxattr, p, x, s, n, fl); break; }
    case 3: case 4: { u d = dst(n); if (in(4)) n = 0; paint(n + 64); if (w == 0) S("sspd=d", getxattr, p, x, d, n); else if (w == 1) S("dspd=d", fgetxattr, f, x, d, n); else S("sspd=d", lgetxattr, p, x, d, n); seen(n + 64); break; }
    case 5: { u d = OUT; n = in(3) ? to(20) : in(2) ? 0 : 500; long r; if (w == 0) r = S("spd=d", listxattr, p, d, n); else if (w == 1) r = S("dpd=d", flistxattr, f, d, n); else r = S("spd=d", llistxattr, p, d, n); u h = 0; if (r > 0 && n) for (long o = 0; o < r; o += strlen((char *)d + o) + 1) h += mix(textsum((char *)d + o)); put(" %08lx", h & 0xffffffff); break; }
    default: if (w == 0) S("ss=d", removexattr, p, x); else if (w == 1) S("ds=d", fremovexattr, f, x); else S("ss=d", lremovexattr, p, x);
  }
}
static long o1, o2;
static void f_copy(void) {
  int x = fd(), y = fd(); u n = in(6) ? len() : slen(); o1 = in(6) ? off() : soff(); o2 = in(6) ? off() : soff(); long *p = in(2) ? &o1 : 0, *q = in(2) ? &o2 : 0; put("off %ld %ld ", p ? o1 : -9, q ? o2 : -9);
  switch (to(3)) { case 0: S("wddpx=d", sendfile, x, y, p, n); break; case 1: S("wdpdpxx=d", copy_file_range, x, p, y, q, n, in(10) ? 1 : 0); break; default: S("wdpdpxx=d", splice, x, p, y, q, n, SOME(1, 2, 4, 16)); }
  if (err != EFAULT) put(" off %ld %ld", p ? o1 : -9, q ? o2 : -9);
}
static struct flock fl;
static void f_fcntl(void) {
  int f = fd(); switch (to(9)) { case 0: S("dd=d", fcntl, f, F_GETFL); break; case 1: S("ddx=d", fcntl, f, F_SETFL, SOME(O_APPEND, O_NONBLOCK, O_NOATIME, O_ASYNC)); break; case 2: S("dd=d", fcntl, f, F_GETFD); break; case 3: S("ddx=d", fcntl, f, F_SETFD, to(3)); break;
    case 4: case 5: fl = (struct flock){.l_type = (short)to(4), .l_whence = (short)to(4), .l_start = in(8) ? off() : soff(), .l_len = in(3) ? 0 : in(4) ? -soff() : soff()}; put("%d %d %ld %ld ", fl.l_type, fl.l_whence, (long)fl.l_start, (long)fl.l_len); S("dd-=d", fcntl, f, ONE(F_SETLK, F_GETLK, F_OFD_SETLK, F_OFD_GETLK), &fl); if (!err) put(" %d %d %ld %ld", fl.l_type, fl.l_whence, (long)fl.l_start, (long)fl.l_len); break;
    case 6: S("ddx=d", fcntl, f, ONE(F_ADD_SEALS, F_GET_SEALS), SOME(1, 2, 4, 8, 16)); break; case 7: S("dd=d", flock, f, ONE(LOCK_SH, LOCK_EX, LOCK_UN, 16, 0) | LOCK_NB); break; default: S("dd=d", fcntl, f, ONE(F_GETOWN, F_GETSIG, F_GETLEASE, F_GETPIPE_SZ, 999, F_GET_RW_HINT)); } }
static void f_sync(void) { int f = fd(); switch (to(5)) { case 0: S("d=d", fsync, f); break; case 1: S("d=d", fdatasync, f); break; case 2: S("dxxx=d", sync_file_range, f, soff(), soff(), to(9)); break; case 3: S("dxxd=d", fadvise64, f, off(), soff(), to(8)); break; default: S("dxx=d", readahead, f, soff(), soff()); } }
static void f_dir(void) { switch (to(4)) { case 0: S("s=d", chdir, in(2) ? "d" : ".."); if (!err && strcmp(getcwd((char[600]){}, 600) ?: "", home) < 0) S("s=d", chdir, home); break; case 1: S("s=d", chdir, home); break; case 2: S("x=d", umask, ONE(022, 0, 077, 0777, 07777)); break; default: { static char w[600]; long r = S("-d=?", getcwd, w, in(4) ? (long)to(9) : 600); if (r > 0) put(" %s", strncmp(w, home, strlen(home)) ? "elsewhere" : w + strlen(home)); } } }
static void f_memfd(void) { S("sx=d", memfd_create, in(8) ? longname : "m", ONE(0, 1, 2, 3, 2, 8, 0x10, 0x1000)); }
static void f_ioctl(void) { static int v; v = (int)to(3); int f = fd(); paint(16); switch (to(5)) { case 0: S("d-p=d", ioctl, f, FIONREAD, OUT); seen(16); break; case 1: S("d-p=d", ioctl, f, FIONBIO, in(9) ? 0 : (u)&v); break; case 2: S("d-=d", ioctl, f, ONE(FIOCLEX, FIONCLEX)); break; case 3: S("d-d=d", ioctl, f, 0x40049409, fd()); break; default: S("d-p=d", ioctl, f, ONE(TCGETS, 0x12345678, TIOCGWINSZ), OUT); } }
static void f_statfs(void) { static struct statfs s; memset(&s, 0, sizeof s); if (in(2)) S("s-=d", statfs, name(), &s); else S("d-=d", fstatfs, fd(), &s); if (!err) put(" %lx %ld %ld", (long)s.f_type, (long)s.f_bsize, (long)s.f_namelen); }

// ---- memory
static u page(void) { return ARENA + to(APAGES) * PG; }
static u span(void) { return in(12) ? (u)ONE(0, -1, 1, 100, 1ul << 47) : in(4) ? 1 + to(5 * PG) : (1 + to(in(4) ? 24 : 5)) * PG; }
static u room(u at, u n) { return at + n > ARENA + APAGES * PG && at + n > at && n < 1ul << 40 ? ARENA + APAGES * PG - at : n; } // stay in the arena
static int prot(void) { return in(20) ? (int)ONE(8, 0x1000000, 0x2000000, 16) : (int)ONE(3, 3, 3, 3, 1, 1, 0, 2, 5, 7, 4); }
static void m_map(void) { u a = page(), n = room(a, span()); int an = in(3) ? 0 : MAP_ANONYMOUS, f = in(25) ? 0 : in(3) ? MAP_SHARED : MAP_PRIVATE; if (in(25)) f = 3; long o = an ? 0 : in(12) ? (long)ONE(1, 100, 1l << 40, -4096) : (long)to(6) * 4096; f |= an | MAP_FIXED | SOME(0, 0, 0, MAP_NORESERVE, MAP_POPULATE, MAP_LOCKED); if (in(10)) f |= MAP_FIXED_NOREPLACE; if (in(20)) a += 8; S("wpxxxdx=d", mmap, a, n, prot(), f, an ? -1 : fd(), o); if (err == ENODEV && a + n <= ARENA + APAGES * PG) munmap((void *)a, n); /* on Linux what lay there is gone also when it then failed */ }
static void m_mapany(void) { u n = span(); long r = S("xxxxdx=?", mmap, 0, n, prot(), ONE(MAP_PRIVATE, MAP_SHARED) | MAP_ANONYMOUS, -1, 0); if (r > 0) { put(" %s", r & 4095 ? "CROOKED" : (u)r < ARENA + APAGES * PG && (u)r + n > ARENA ? "in the arena" : ""); syscall(SYS_munmap, r, n); } }
static void m_unmap(void) { u a = page(), n = room(a, span()); if (in(20)) a += 8; S("px=d", munmap, a, n); }
static void m_protect(void) { u a = page(), n = room(a, span()); if (in(20)) a += 8; S("pxx=d", mprotect, a, n, prot()); }
static void m_remap(void) { u a = page(), n = room(a, in(8) ? 0 : span()), t = page(), m = room(t, span()); int f = (int)ONE(3, 3, 3, 7, 0, 5, 2, 8); if (f == 1) f = 3; if (!(f & 2)) { if (m > n) m = n; } long r = S("pxxxp=?", mremap, a, n, m, f, t); if (r > 0) { put(" "); ptr(r); } if (err && f & 2 && t >= ARENA && !(t % PG) && m <= ARENA + APAGES * PG - t) { munmap((void *)t, m); u to_ = (m + PG - 1) / PG * PG, from_ = (n + PG - 1) / PG * PG; if (from_ > to_ && !(a % PG)) munmap((void *)(a + to_), from_ - to_); } /* before 6.17 Linux took away what lay there, and what the range was too long by, also when it then failed */ }
static void m_advise(void) { u a = page(), n = room(a, span()); if (in(20)) a += 8; S("pxd=d", madvise, a, n, ONE(MADV_DONTNEED, MADV_DONTNEED, MADV_DONTNEED, MADV_WILLNEED, MADV_NORMAL, MADV_RANDOM, MADV_REMOVE, MADV_DONTFORK, MADV_DOFORK, MADV_HUGEPAGE, MADV_NOHUGEPAGE, MADV_WIPEONFORK, MADV_KEEPONFORK, MADV_POPULATE_READ, MADV_POPULATE_WRITE, MADV_DONTDUMP, 24, 99, -1)); }
static void m_sync(void) { u a = page(), n = room(a, span()); switch (to(4)) { case 0: S("px=d", mlock, a, n); break; case 1: S("px=d", munlock, a, n); break; default: if (in(20)) a += 8; S("pxx=d", msync, a, n, ONE(MS_SYNC, MS_ASYNC, MS_INVALIDATE, MS_SYNC | MS_INVALIDATE, 5, 0, 8)); } }
static void touch(u a, int write, int width, u v) { // the program itself reads or writes
  put("%s%d ", write ? "store" : "load", width); ptr(a); touching = 1;
  if (!sigsetjmp(back, 1)) { u x = 0; if (write) { if (width == 1) *(volatile b *)a = (b)v; else *(volatile u *)a = v; } else x = width == 1 ? *(volatile b *)a : *(volatile u *)a; touching = 0; put(write ? " = ok" : " = %lx", x); }
  else { touching = 0; put(" = signal %d code %d at ", why_no, why_code); ptr(why_at); } told();
}
static void m_touch(void) { u a = page() + (in(3) ? to(PG - 8) : in(8) ? PG - 4 : 0); touch(a, to(2), in(2) ? 1 : 8, rnd() | 1); }
static void m_fill(void) { u a = page(), n = 1 + to(6); put("fill "); ptr(a); put(" %lu", n); touching = 1; volatile u k = 0; if (!sigsetjmp(back, 1)) { for (; k < n && a + k * PG < ARENA + APAGES * PG; k++) *(volatile u *)(a + k * PG + 16) = mix(a + k); touching = 0; put(" = ok"); } else { touching = 0; put(" = %lu then signal %d code %d", k, why_no, why_code); } told(); }
static void m_brk(void) { static u first; if (!first) first = syscall(SYS_brk, 0); u want = first + ONE(0, 1, 4096, 8192, 100000, 5000); long r = syscall(SYS_brk, want); put("brk %ld = %ld", (long)(want - first), (long)(r - first)); if ((u)r == want && want > first) { put(" "); touch(want - 1, 1, 1, 7); } }
static void m_incore(void) { u a = page(), n = room(a, span()); paint(64); S("pxp=d", mincore, a, n, in(20) ? badptr() : OUT); }
static void m_vm(void) { struct iovec *x = iov, *y = iov + 6; u n = slen() % 9000; int wr = to(2); paint(n + 64); x[0] = (struct iovec){(void *)(wr ? IN : OUT), n}; y[0] = (struct iovec){(void *)(page() + to(PG)), n}; put("vm %d ", wr); ptr((u)y[0].iov_base); put(" %lu ", n); if (wr) S("-ppppx=d", process_vm_writev, getpid(), x, 1, y, 1, 0); else S("-ppppx=d", process_vm_readv, getpid(), x, 1, y, 1, 0); if (!wr) seen(n + 64); }
static void m_maps(void) { // the list of the memory's parts, neighbours of one kind drawn together, for two kernels may join them differently
  int f = open("/proc/self/maps", O_RDONLY | O_CLOEXEC); if (f < 0) { put("maps E%d", errno); return; } static char t[1 << 17]; u n = 0; long r; while (n < sizeof t - 1 && (r = read(f, t + n, sizeof t - 1 - n)) > 0) n += r; close(f); t[n] = 0; put("maps"); u lo = 0, hi = 0; char how[8] = "";
  for (char *l = strtok(t, "\n"); l; l = strtok(0, "\n")) { u x, y, o; char p[8]; if (sscanf(l, "%lx-%lx %7s %lx", &x, &y, p, &o) != 4 || x < ARENA || y > ARENA + APAGES * PG) continue; if (x == hi && !strcmp(p, how)) { hi = y; continue; } if (hi) put(" %lx-%lx%s", (lo - ARENA) >> 12, (hi - ARENA) >> 12, how); lo = x; hi = y; strcpy(how, p); }
  if (hi) put(" %lx-%lx%s", (lo - ARENA) >> 12, (hi - ARENA) >> 12, how);
}

// ---- pipes
static int two[2];
static void p_pipe(void) { two[0] = two[1] = -7; S("-x=d", pipe2, in(30) ? badptr() : (u)two, in(8) ? (long)ONE(O_CLOEXEC, O_DIRECT, 0x1234567, O_DIRECT | O_NONBLOCK) : in(4) ? 0 : O_NONBLOCK); put(" %d %d", two[0], two[1]); }
static void p_size(void) { if (in(3)) S("dd=d", fcntl, fd(), F_GETPIPE_SZ); else S("ddx=d", fcntl, fd(), F_SETPIPE_SZ, ONE(4096, 8192, 1, 0, 65536, 5000, 1 << 20, (1 << 20) + 1, -1, 1u << 31)); }
static void p_tee(void) { S("wddxx=d", tee, fd(), fd(), len(), SOME(1, 2, 4, 8, 99)); }
static void p_vmsplice(void) { u all; int o = to(2), n = iovs(o, &all); if (o) paint(all + 128); iovtold(n); S("wdpdx=d", vmsplice, fd(), iov, n, SOME(1, 2, 4)); if (o) seen(all + 128); }
static struct pollfd pf[6];
static void p_poll(void) { int n = to(6); for (int k = 0; k < n; k++) pf[k] = (struct pollfd){fd(), (short)ONE(POLLIN, POLLOUT, POLLIN | POLLOUT, 0, 0x7fff, POLLRDHUP, POLLPRI), 77}; for (int k = 0; k < n; k++) put("%d:%x ", pf[k].fd, pf[k].events); if (in(2)) S("wpdd=d", poll, in(30) ? badptr() : (u)pf, n, ONE(0, 0, 5)); else { static struct timespec t; t = (struct timespec){0, ONE(0, 1000000, 1000000000, -1)}; S("wpdpp=d", ppoll, pf, n, &t, 0, 8); } for (int k = 0; k < n; k++) put(" %x", pf[k].revents); }
static void p_select(void) { static fd_set r, w, x; static struct timeval t; FD_ZERO(&r); FD_ZERO(&w); FD_ZERO(&x); for (int k = 0; k < 4; k++) { int f = 3 + to(8); if (in(2)) FD_SET(f, &r); if (in(2)) FD_SET(f, &w); if (in(3)) FD_SET(f, &x); } t = (struct timeval){0, ONE(0, 2000)}; put("%lx %lx %lx ", r.fds_bits[0], w.fds_bits[0], x.fds_bits[0]); S("wdpppp=d", select, in(12) ? (long)ONE(-1, 0, 5, 1024, 99999) : 16, &r, &w, in(2) ? &x : 0, &t); put(" %lx %lx %lx", r.fds_bits[0], w.fds_bits[0], x.fds_bits[0]); }
static void p_fifo(void) { S("sx=d", mknod, "p", S_IFIFO | 0644); S("wsx=d", open, "p", ONE(O_RDONLY, O_WRONLY, O_RDWR, O_RDWR) | O_NONBLOCK); }

// ---- sockets: neighbours in one machine
static union { struct sockaddr s; struct sockaddr_in i; struct sockaddr_un un; struct sockaddr_in6 i6; b raw[200]; } sa, sb;
static u port0; // each sequence has ports of its own
static socklen_t where(void) {
  memset(&sa, 0, sizeof sa); switch (to(9)) { case 0: case 1: case 2: case 3: sa.i = (struct sockaddr_in){.sin_family = AF_INET, .sin_port = htons(port0 + to(3)), .sin_addr = {htonl(in(6) ? INADDR_ANY : INADDR_LOOPBACK)}}; put("ip%lu ", ntohs(sa.i.sin_port) - port0); return 16;
    case 4: case 5: sa.un.sun_family = AF_UNIX; strcpy(sa.un.sun_path, to(2) ? "u" : "v"); put("un%s ", sa.un.sun_path); return 2 + (in(3) ? 2 : 1); case 6: sa.un.sun_family = AF_UNIX; sa.un.sun_path[1] = 'x'; sa.un.sun_path[2] = to(2); snprintf(sa.un.sun_path + 3, 40, "%d", (int)port0); put("unx%d ", sa.un.sun_path[2]); return 3 + 6; case 7: sa.s.sa_family = (sa_family_t)ONE(0, 99, AF_INET); put("odd%d ", sa.s.sa_family); return (socklen_t)ONE(16, 2, 0, 200);
    default: sa.i6 = (struct sockaddr_in6){.sin6_family = AF_INET6, .sin6_port = htons(port0 + to(3)), .sin6_addr = in(2) ? in6addr_loopback : in6addr_any}; put("ip6-%lu ", ntohs(sa.i6.sin6_port) - port0); return 28; } }
static void sockname(socklen_t n) { if (n > sizeof sb) n = sizeof sb; if (!n) { put(" none"); return; } if (sb.s.sa_family == AF_INET) { u p = ntohs(sb.i.sin_port); put(" ip %x:%s%lu", ntohl(sb.i.sin_addr.s_addr), p >= port0 && p < port0 + 3 ? "+" : p ? "some" : "", p >= port0 && p < port0 + 3 ? p - port0 : 0); } else if (sb.s.sa_family == AF_INET6) { u p = ntohs(sb.i6.sin6_port); put(" ip6 %08lx:%s", sum(&sb.i6.sin6_addr, 16) & 0xffffffff, p >= port0 && p < port0 + 3 ? "own" : p ? "some" : "0"); } else if (sb.s.sa_family == AF_UNIX) put(" un %d %s", n, n == 2 ? "" : sb.un.sun_path[0] ? sb.un.sun_path : "abstract"); else put(" family %d len %d", sb.s.sa_family, n); }
// the loopback hands over in its own time on both: a moment for it, so that the order is fixed
static void calm(void) { if (logging) usleep(300); }
static void n_socket(void) { int t = (int)ONE(SOCK_STREAM, SOCK_STREAM, SOCK_DGRAM, SOCK_SEQPACKET, SOCK_RAW, 9), fam = (int)ONE(AF_UNIX, AF_INET, AF_INET, AF_INET6, 77); S("dxd=d", socket, fam, t | (in(6) ? 0 : SOCK_NONBLOCK) | (in(6) ? SOCK_CLOEXEC : 0), in(12) ? (long)ONE(6, 17, 1, 255, -1) : 0); }
static void n_pair(void) { two[0] = two[1] = -7; S("dxd-=d", socketpair, in(12) ? AF_INET : AF_UNIX, ONE(SOCK_STREAM, SOCK_DGRAM, SOCK_SEQPACKET) | (in(6) ? 0 : SOCK_NONBLOCK), in(20) ? 5 : 0, two); if (!err) put(" %d %d", two[0], two[1]); }
static void n_tcp(void) { // a connection, step by step; what stands in between may fail
  int f[3]; memset(&sa, 0, sizeof sa); sa.i = (struct sockaddr_in){.sin_family = AF_INET, .sin_port = htons(port0 + 10 + to(2)), .sin_addr = {htonl(INADDR_LOOPBACK)}}; int one = 1; f[0] = socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK, 0); setsockopt(f[0], SOL_SOCKET, SO_REUSEADDR, &one, 4); int x = bind(f[0], &sa.s, 16) ? errno : 0, y = listen(f[0], 3) ? errno : 0; f[1] = socket(AF_INET, SOCK_STREAM, 0); alarm_on(); int z = connect(f[1], &sa.s, 16) ? errno : 0; f[2] = accept4(f[0], 0, 0, SOCK_NONBLOCK) ; int w = f[2] < 0 ? errno : 0; alarm_off(); fcntl(f[1], F_SETFL, O_NONBLOCK); close(f[0]); put("tcp %d %d %d = E%d E%d E%d E%d", f[0], f[1], f[2], x, y, z, w); told(); }
static void n_bind(void) { socklen_t n = where(); S("d-d=d", bind, fd(), in(30) ? badptr() : (u)&sa, n); }
static void n_listen(void) { S("dd=d", listen, fd(), ONE(0, 1, 5, -1, 4096)); }
static void n_connect(void) { socklen_t n = where(); S("wd-d=d", connect, fd(), &sa, n); calm(); }
static void n_accept(void) { calm(); socklen_t n = in(5) ? (socklen_t)to(20) : sizeof sb; memset(&sb, 0, sizeof sb); int with = to(2); long r = in(2) ? S("wd--x=d", accept4, fd(), with ? &sb : 0, with ? &n : 0, ONE(0, SOCK_NONBLOCK, SOCK_NONBLOCK, SOCK_CLOEXEC, 5)) : S("wd--=d", accept, fd(), with ? &sb : 0, with ? &n : 0); if (r >= 0 && with) { put(" len %d", n); sockname(n); } }
static void n_name(void) { socklen_t n = in(5) ? (socklen_t)to(20) : sizeof sb; memset(&sb, 0, sizeof sb); long r = in(2) ? S("d--=d", getsockname, fd(), &sb, &n) : S("d--=d", getpeername, fd(), &sb, &n); if (!r) { put(" len %d", n); if (n >= 16) sockname(n); } }
static int mflags(void) { return (int)(in(2) ? MSG_DONTWAIT : in(8) ? SOME(MSG_OOB, MSG_PEEK, MSG_TRUNC, MSG_WAITALL, MSG_DONTWAIT, MSG_NOSIGNAL, MSG_MORE, MSG_EOR, MSG_ERRQUEUE, MSG_DONTROUTE) : SOME(MSG_PEEK, MSG_TRUNC, MSG_NOSIGNAL, MSG_WAITALL) | MSG_DONTWAIT); }
static void n_send(void) { u n = in(8) ? len() : slen(); if (n > INN && n < 0x7fffffff) n = 100; int f = fd(), m = mflags(); u s = src(n); if (in(3)) { socklen_t l = where(); S("wdpxx-d=d", sendto, f, s, n, m, &sa, l); } else S("wdpxx=d", sendto, f, s, n, m); calm(); }
static void n_recv(void) { calm(); u n = in(8) ? len() : slen(); u d = dst(n); paint(n < OUTN ? n + 128 : OUTN); socklen_t l = sizeof sb; memset(&sb, 0, sizeof sb); int with = to(2); long r = S("wdpxx--=d", recvfrom, fd(), d, n, mflags(), with ? &sb : 0, with ? &l : 0); if (r >= 0 && with) { put(" from %d", l); if (l) sockname(l); } seen(n < OUTN ? n + 128 : OUTN); }
static struct msghdr mh; static u ctl[40];
static void n_sendmsg(void) { u all; int n = iovs(0, &all); mh = (struct msghdr){.msg_iov = iov, .msg_iovlen = n}; if (in(2)) { mh.msg_control = ctl; struct cmsghdr *c = (void *)ctl; int k = 1 + to(3); *c = (struct cmsghdr){CMSG_LEN(4 * k), SOL_SOCKET, in(12) ? 99 : SCM_RIGHTS}; for (int i = 0; i < k; i++) { ((int *)CMSG_DATA(c))[i] = fd(); put("fd%d ", ((int *)CMSG_DATA(c))[i]); } mh.msg_controllen = CMSG_SPACE(4 * k); if (in(20)) c->cmsg_len = ONE(0, 15, 9999); } iovtold(n); S("wd-x=d", sendmsg, fd(), &mh, mflags()); calm(); }
static void n_recvmsg(void) { calm(); u all; int n = iovs(1, &all); memset(ctl, 0, sizeof ctl); mh = (struct msghdr){.msg_iov = iov, .msg_iovlen = n, .msg_control = ctl, .msg_controllen = in(4) ? to(40) : sizeof ctl}; paint(all + 128); iovtold(n); long r = S("wd-x=d", recvmsg, fd(), &mh, mflags() | (in(6) ? MSG_CMSG_CLOEXEC : 0)); if (r >= 0) { put(" flags %x ctl %lu", mh.msg_flags, (u)mh.msg_controllen); for (struct cmsghdr *c = CMSG_FIRSTHDR(&mh); c; c = CMSG_NXTHDR(&mh, c)) { put(" c%d:%d:%lu", c->cmsg_level, c->cmsg_type, (u)c->cmsg_len); if (c->cmsg_type == SCM_RIGHTS && c->cmsg_level == SOL_SOCKET) for (u i = 0; i < (c->cmsg_len - 16) / 4; i++) put(" %d", ((int *)CMSG_DATA(c))[i]); } } seen(all + 128); }
static void n_shut(void) { S("dd=d", shutdown, fd(), in(10) ? 7 : (int)to(3)); calm(); }
static void n_opt(void) { static int v[4]; socklen_t n = in(8) ? (socklen_t)to(9) : 4; int l = (int)ONE(SOL_SOCKET, SOL_SOCKET, IPPROTO_TCP, IPPROTO_IP), o = l == SOL_SOCKET ? (int)ONE(SO_REUSEADDR, SO_TYPE, SO_ERROR, SO_KEEPALIVE, SO_BROADCAST, SO_LINGER, SO_RCVLOWAT, SO_ACCEPTCONN, SO_DOMAIN, SO_PROTOCOL, SO_OOBINLINE, SO_REUSEPORT, SO_PASSCRED, SO_PRIORITY, 999) : l == IPPROTO_TCP ? (int)ONE(TCP_NODELAY, TCP_KEEPIDLE, TCP_KEEPINTVL, TCP_KEEPCNT, TCP_CORK, TCP_DEFER_ACCEPT, TCP_SYNCNT, TCP_USER_TIMEOUT, 999) : (int)ONE(IP_TTL, IP_TOS, IP_RECVERR, IP_PKTINFO, 999); v[0] = (int)ONE(0, 1, 1, 5, -1, 100000); v[1] = v[2] = v[3] = 0; int f = fd(); if (in(2)) { S("dddd=d", getsockopt, f, l, o, v, &n); if (!err) put(" %d %d len %d", v[0], v[1], n); } else { put("v%d ", v[0]); S("ddd-d=d", setsockopt, f, l, o, v, n); } }

// ---- things that wait for things
static struct epoll_event ev[8];
static void e_make(void) { switch (to(5)) { case 0: S("x=d", epoll_create1, ONE(0, 0, EPOLL_CLOEXEC, 1)); break; case 1: S("dx=d", eventfd2, ONE(0, 1, 5, -1), ONE(0, 1, EFD_NONBLOCK, EFD_NONBLOCK, EFD_NONBLOCK | EFD_SEMAPHORE, 8)); break; case 2: S("dx=d", timerfd_create, ONE(0, 1, 7, 8, 1, 1, 99), ONE(TFD_NONBLOCK, TFD_NONBLOCK, TFD_CLOEXEC, 5)); break; case 3: { static u set; set = 1ul << (SIGUSR1 - 1) | 1ul << (RT1 - 1); S("d-dx=d", signalfd4, in(4) ? fd() : -1, &set, in(20) ? 4 : 8, ONE(SFD_NONBLOCK, SFD_NONBLOCK, 5)); break; } default: S("x=d", inotify_init1, ONE(IN_NONBLOCK, IN_NONBLOCK, IN_CLOEXEC | IN_NONBLOCK, 5)); } }
static void e_ctl(void) { ev[0] = (struct epoll_event){(uint32_t)ONE(EPOLLIN, EPOLLIN, EPOLLOUT, EPOLLIN | EPOLLOUT, EPOLLIN | EPOLLET, EPOLLOUT | EPOLLET, EPOLLIN | EPOLLONESHOT, EPOLLIN | EPOLLEXCLUSIVE, EPOLLRDHUP | EPOLLIN, 0, -1), {.u64 = to(100)}}; put("%x:%lu ", ev[0].events, (u)ev[0].data.u64); S("dddp=d", epoll_ctl, fd(), in(20) ? 9 : (int)ONE(1, 1, 1, 2, 3), fd(), in(30) ? badptr() : (u)ev); }
static void e_wait(void) { memset(ev, 0, sizeof ev); int n = in(12) ? (int)ONE(0, -1, 1 << 30) : 1 + (int)to(8); long r = in(3) ? S("wdpddpd=d", epoll_pwait, fd(), ev, n, ONE(0, 3), 0, 8) : S("wdpdd=d", epoll_wait, fd(), ev, n, ONE(0, 0, 5)); if (r > 0 && r <= 8) { u h = 0; for (int k = 0; k < r; k++) put(" %x:%lu", ev[k].events, (u)ev[k].data.u64); (void)h; } }
static void e_event(void) { static u v; int f = fd(); if (in(2)) { paint(16); S("wdpd=d", read, f, OUT, in(5) ? (long)to(9) : 8); seen(16); } else { v = ONE(1, 1, 2, 0, -1, -2, 100); put("v%ld ", (long)v); S("wdpd=d", write, f, &v, 8); } }
static struct itimerspec it, was;
static void e_timer(void) { int f = fd(); it = (struct itimerspec){{0, ONE(0, 0, 1000000000)}, {ONE(0, 0, 1000, 0, -1), ONE(0, 1, 1000000, 5000000, 1000000000)}}; put("%ld.%ld ", it.it_value.tv_sec, it.it_value.tv_nsec); if (in(4)) { S("d-=d", timerfd_gettime, f, &was); if (!err) put(" %d", was.it_value.tv_sec || was.it_value.tv_nsec); } else { S("dx--=d", timerfd_settime, f, ONE(0, 0, 0, 1, 2, 4), &it, in(2) ? &was : 0); if (logging) usleep(12000); } }
static void e_watch(void) { int f = fd(); if (in(4)) S("dd=d", inotify_rm_watch, f, ONE(1, 2, 3, -1)); else S("dsx=d", inotify_add_watch, f, in(2) ? "." : name(), ONE(IN_ALL_EVENTS, IN_CREATE | IN_DELETE, IN_MODIFY | IN_CLOSE, 0, IN_ALL_EVENTS | IN_ONESHOT, IN_MOVE, IN_ALL_EVENTS | IN_ONLYDIR, IN_ATTRIB | IN_MASK_ADD)); }
static void e_notes(void) { // inotify: the cookies are numbers of the machine
  int f = fd(); paint(4096); long r = S("wdpd=d", read, f, OUT, in(8) ? 20 : 4000); if (r > 0 && logging) { char is[32] = "", want[32] = "", p[32]; snprintf(p, 32, "/proc/self/fd/%d", f); if (readlink(p, is, 31) > 0 && !strcmp(is, "anon_inode:inotify")) for (long o = 0; o + 16 <= r;) { struct inotify_event *e = (void *)(OUT + o); put(" (%d %x %s)", e->wd, e->mask, e->len ? e->name : ""); o += 16 + e->len; } else if (strcmp(is, "anon_inode:[signalfd]")) seen(4096); (void)want; }
}

// ---- signals, clocks, futexes
static int sig(void) { return (int)ONE(SIGUSR1, SIGUSR1, SIGUSR2, RT1, RT2, SIGCHLD, SIGURG, SIGWINCH, SIGPIPE, SIGTERM, 0); }
static u sset(void) { u s = 0; for (int k = 0; k < 4; k++) { int n = sig(); if (n) s |= 1ul << (n - 1); } return in(12) ? ~(1ul << (SIGALRM - 1) | 1ul << (SIGSEGV - 1) | 1ul << (SIGBUS - 1)) : s; }
static u ss, os_;
static void s_kill(void) { int n = in(20) ? (int)ONE(65, -1, 100) : sig(), p = getpid(); switch (to(4)) { case 0: S("Pd=d", kill, p, n); break; case 1: S("PPd=d", tgkill, p, p, n); break; case 2: S("Pd=d", tkill, p, n); break; default: { static siginfo_t i; memset(&i, 0, sizeof i); i.si_signo = n; i.si_code = (int)ONE(SI_QUEUE, SI_QUEUE, SI_QUEUE, -5, SI_USER, 5); i.si_pid = p; i.si_uid = 7; i.si_int = (int)to(100); put("c%d v%d ", i.si_code, i.si_int); S("Pd-=d", rt_sigqueueinfo, p, n, &i); } } }
static void s_mask(void) { ss = sset(); put("%lx ", ss); S("dppd=d", rt_sigprocmask, in(20) ? 7 : (int)to(3), in(20) ? badptr() : (u)&ss, &os_, in(20) ? 4 : 8); if (!err) put(" %lx", os_); }
static void s_pending(void) { ss = 0; S("-d=d", rt_sigpending, &ss, 8); put(" %lx", ss); }
static void s_wait(void) { static siginfo_t i; memset(&i, 0, sizeof i); static struct timespec t; t = (struct timespec){0, ONE(0, 0, 2000000, 1000000000)}; ss = sset(); put("%lx ", ss); S("w---d=d", rt_sigtimedwait, &ss, &i, &t, 8); if (!err) put(" %d %d %d", i.si_signo, i.si_code, i.si_code == SI_QUEUE ? i.si_int : 0); }
static void s_action(void) { static struct sigaction a, o; memset(&a, 0, sizeof a); a.sa_flags = (int)(SA_SIGINFO | SOME(SA_RESTART, SA_NODEFER, SA_RESETHAND, SA_ONSTACK)); int n = in(12) ? (int)ONE(0, 65, SIGKILL, SIGSTOP) : sig(); if (in(4)) a.sa_handler = SIG_IGN, a.sa_flags &= ~SA_SIGINFO; else a.sa_sigaction = on_sig; *(u *)&a.sa_mask = sset(); errno = 0; int r = sigaction(n, &a, &o); put("sigaction %d %x %s = %d E%d", n, a.sa_flags, a.sa_handler == SIG_IGN ? "ignore" : "tell", r, r ? errno : 0); if (!r) put(" %x %lx %d", o.sa_flags & ~0x04000000, *(u *)&o.sa_mask, o.sa_handler == SIG_IGN ? 1 : o.sa_handler == SIG_DFL ? 0 : 2); told(); }
static void s_suspend(void) { ss = sset() & ~(1ul << (SIGALRM - 1)); put("%lx ", ss); S("w-d=d", rt_sigsuspend, &ss, 8); }
static void s_stack(void) { static stack_t s, o; static b st[32768] __attribute__((aligned(64))); s = (stack_t){st, (int)ONE(0, 0, SS_DISABLE, 5, 1u << 31), (u)ONE(32768, 32768, 100, 0)}; memset(&o, 0, sizeof o); S("--=d", sigaltstack, in(3) ? 0 : &s, &o); if (!err) put(" %x %lu", o.ss_flags, (u)o.ss_size); }
static int tm_[4] = {-9, -9, -9, -9}; // no timer yet: Linux gives a failed timer_create a number too, so 0 may be one here and none there

static void s_timer(void) { int k = to(4); switch (to(6)) { case 0: case 1: { static struct sigevent e; memset(&e, 0, sizeof e); e.sigev_notify = (int)ONE(SIGEV_SIGNAL, SIGEV_SIGNAL, SIGEV_NONE, 77); e.sigev_signo = in(20) ? 99 : RT1; e.sigev_value.sival_int = k; S("d--=d", timer_create, ONE(CLOCK_MONOTONIC, CLOCK_REALTIME, 1, 1, 99), in(8) ? 0 : &e, &tm_[k]); break; } case 2: case 3: it = (struct itimerspec){{0, 0}, {ONE(0, 0, 1000, -1), ONE(1, 1000000, 0, 1000000000)}}; put("%ld.%ld ", it.it_value.tv_sec, it.it_value.tv_nsec); S("-d-=d", timer_settime, tm_[k], ONE(0, 0, 1), &it); if (logging) usleep(8000); told(); break; case 4: S("-=d", timer_getoverrun, tm_[k]); break; default: S("-=d", timer_delete, tm_[k]); if (!err) tm_[k] = -1; } }
static uint32_t *F(void) { return (uint32_t *)(OUT + OUTN - 4096) + to(4); }
static int pi_; // words that held a lock with inheritance: a thread's number is in there, which is not the same on two machines
static void s_futex(void) {
  uint32_t *f = F(), *g = F(); static struct timespec t; t = (struct timespec){0, ONE(0, 1000000, 2000000, 1000000000)}; int p = in(2) ? FUTEX_PRIVATE_FLAG : 0; uint32_t v = to(3); if (in(3)) *f = v, *g = 0; if (in(30)) f = (uint32_t *)(in(2) ? badptr() : (u)f + 1); put("f%lu g%lu ", ((u)f >> 2) & 3, ((u)g >> 2) & 3);
  switch (to(10)) { case 0: case 1: S("w-xd-=d", futex, f, FUTEX_WAIT | p, v, &t); break; case 2: S("-xd=d", futex, f, FUTEX_WAKE | p, ONE(0, 1, -1, INT_MAX)); break; case 3: S("w-xd--x=d", futex, f, FUTEX_WAIT_BITSET | p | (in(3) ? FUTEX_CLOCK_REALTIME : 0), v, &t, 0, ONE(-1, 1, 0)); break; case 4: S("-xdd-x=d", futex, f, FUTEX_CMP_REQUEUE | p, 1, ONE(1, 0, -1), g, v); break; case 5: if (pi_ >> (g - (uint32_t *)(OUT + OUTN - 4096)) & 1) *g = 0; S("-xdd-x=d", futex, f, FUTEX_WAKE_OP | p, 1, 1, g, ONE(0x01001001, 0x10001000, 0x21002001, 0x31003000, 0x81001001, 0xf0fff001, 0x61000000)); put(" %x", *g); break; case 6: S("w-xd-=d", futex, f, FUTEX_LOCK_PI | p, 0, &t); pi_ |= 1 << ((u)f >> 2 & 3); break; /* a moment long past, for no signal ends this wait */ case 7: S("-xd=d", futex, f, FUTEX_UNLOCK_PI | p, 0); break; case 8: S("-xd=d", futex, f, FUTEX_TRYLOCK_PI | p, 0); pi_ |= 1 << ((u)f >> 2 & 3); break; default: S("-xd=d", futex, f, ONE(77, FUTEX_FD, FUTEX_WAKE_BITSET, FUTEX_REQUEUE, FUTEX_CLOCK_REALTIME), 1, 0, g, 0); }
}
static void s_sleep(void) { static struct timespec t, r; t = (struct timespec){ONE(0, 0, 0, -1), ONE(0, 1000, 1000000, 1000000000, -1)}; put("%ld.%ld ", t.tv_sec, t.tv_nsec); S("wdx--=d", clock_nanosleep, ONE(0, 1, 7, 2, 3, 99, 4), ONE(0, 0, 1), &t, &r); }

// ---- processes
static int kids[8]; static int nkids;
static int kid(void) { return in(10) ? (int)ONE(1, 999999, -999999, INT_MIN) : nkids ? kids[to(nkids)] : 999998; }
static void say_status(int s) { if (WIFEXITED(s)) put(" exit %d", WEXITSTATUS(s)); else if (WIFSIGNALED(s)) put(" killed %d%s", WTERMSIG(s), WCOREDUMP(s) ? " core" : ""); else if (WIFSTOPPED(s)) put(" stopped %d", WSTOPSIG(s)); else put(" status %x", s); }
static void x_wait(void) { static int st; st = 0; if (in(2)) { long r = S("wP-x-=p", wait4, in(3) ? -1 : kid(), &st, ONE(0, 0, WNOHANG, WUNTRACED, WCONTINUED | WNOHANG, __WALL, __WCLONE, 0x100), 0); if (r > 0) say_status(st); } else { static siginfo_t i; memset(&i, 0, sizeof i); long r = S("wdP-x-=d", waitid, ONE(P_ALL, P_PID, P_PID, P_PGID, 9), kid(), &i, ONE(WEXITED, WEXITED | WNOHANG, WEXITED | WNOWAIT, WSTOPPED | WNOHANG, 0, WNOHANG), 0); if (!r) put(" P%d %d %d %d", pidname(i.si_pid), i.si_signo, i.si_code, i.si_status); } }
static void x_prctl(void) { switch (to(8)) { case 0: S("d=d", prctl, PR_GET_DUMPABLE); break; case 1: S("dd=d", prctl, PR_SET_DUMPABLE, to(4)); break; case 2: S("dp=d", prctl, PR_SET_NAME, in(9) ? badptr() : IN); break; case 3: paint(64); S("dp=d", prctl, PR_GET_NAME, OUT); break; case 4: S("dd=d", prctl, PR_SET_PDEATHSIG, ONE(0, 9, 99)); break; case 5: S("dddd=d", prctl, PR_SET_NO_NEW_PRIVS, ONE(1, 1, 0), 0, 0); break; case 6: S("dd=d", prctl, ONE(PR_GET_NO_NEW_PRIVS, PR_GET_SECCOMP, PR_GET_KEEPCAPS, PR_GET_TIMERSLACK, PR_GET_TSC, 999), 0); break; default: S("dd=d", prctl, ONE(PR_SET_KEEPCAPS, PR_SET_CHILD_SUBREAPER, PR_CAPBSET_READ), to(3)); } }
static void x_group(void) { switch (to(7)) { case 0: S("PP=d", setpgid, 0, 0); break; case 1: S("PP=d", setpgid, kid(), ONE(0, -1, 0)); break; case 2: S("P=p", getpgid, in(2) ? 0 : kid()); break; case 3: S("P=p", getsid, in(2) ? 0 : kid()); break; case 4: S("=p", setsid, 0); break; case 5: S("=p", getpgrp, 0); break; default: S("Pd=d", kill, in(2) ? kid() : -getpid(), 0); } }
static void x_limit(void) { static struct rlimit n, o; int r = (int)ONE(RLIMIT_NOFILE, RLIMIT_CORE, RLIMIT_STACK, RLIMIT_NPROC, RLIMIT_MEMLOCK, 99, RLIMIT_CPU); n = (struct rlimit){(u)ONE(20, 100, 0, -1), (u)ONE(100, 1024, 10, -1)}; if (r == RLIMIT_STACK || r == RLIMIT_CPU || r == RLIMIT_NPROC) n = (struct rlimit){-1, -1}; o = (struct rlimit){0, 0}; int set = to(2); if (set) put("%ld/%ld ", (long)n.rlim_cur, (long)n.rlim_max); S("dd--=d", prlimit64, 0, r, set ? &n : 0, set ? 0 : &o); if (!set && !err && r != RLIMIT_NPROC && r != RLIMIT_MEMLOCK) put(" %ld/%ld", (long)o.rlim_cur, (long)o.rlim_max); }
static void x_sched(void) { static struct sched_param p; p.sched_priority = (int)ONE(0, 0, 1, 99, 100); switch (to(8)) { case 0: S("d=d", sched_getscheduler, 0); break; case 1: put("prio%d ", p.sched_priority); S("dd-=d", sched_setscheduler, 0, ONE(SCHED_OTHER, SCHED_BATCH, SCHED_IDLE, 99, SCHED_FIFO), &p); { p.sched_priority = 0; syscall(SYS_sched_setscheduler, 0, SCHED_OTHER, &p); } break; case 2: S("dd=d", getpriority, ONE(0, 1, 2, 5), 0); break; case 3: S("ddd=d", setpriority, 0, 0, ONE(0, 1, 5, 100, -1)); break; case 4: S("=d", sched_yield, 0); break; case 5: if (in(2)) S("d=d", sched_get_priority_max, ONE(0, 1, 2, 3, 5, 9)); else S("d=d", sched_get_priority_min, ONE(0, 1, 2, 3, 5, 9)); break; case 6: paint(200); S("ddp=d", sched_getaffinity, 0, ONE(8, 7, 128, 0), OUT); break; default: S("d=d", alarm, 0); } }
static void x_ids(void) { switch (to(8)) { case 0: S("=d", getuid, 0); break; case 1: S("=d", geteuid, 0); break; case 2: S("ddd=d", setresuid, ONE(-1, 1000, 0, -1), ONE(-1, 1000, 0, -1), ONE(-1, 1000, 0, -1)); break; case 3: S("ddd=d", setresgid, ONE(-1, 1000, 0), ONE(-1, 1000, 0), ONE(-1, 1000, 0)); break; case 4: S("dd=d", setreuid, ONE(-1, 1000, 0), ONE(-1, 1000, 0)); break; case 5: paint(64); S("dp=d", getgroups, ONE(0, 10, -1), OUT); seen(64); break; case 6: S("d=d", setfsuid, ONE(-1, 1000, 0)); break; default: { static u h[1], c[3]; h[0] = 0x20080522; memset(c, 0, sizeof c); S("--=d", capget, h, c); put(" %lx %lx", c[0], c[1]); } } }
static void x_closerange(void) { S("ddx=d", close_range, ONE(3, 5, 10, 0x7fffffff, 9), ONE(4, 8, -1, 12), ONE(0, 0, CLOSE_RANGE_CLOEXEC, CLOSE_RANGE_UNSHARE, 99)); }
static void x_pidfd(void) { static siginfo_t i; memset(&i, 0, sizeof i); switch (to(3)) { case 0: S("Px=d", pidfd_open, in(3) ? getpid() : kid(), ONE(0, 0, O_NONBLOCK, 1)); break; case 1: S("dd-x=d", pidfd_send_signal, fd(), ONE(0, SIGUSR1, 99), 0, 0); break; default: S("wd-d-x=d", waitid, P_PIDFD, fd(), &i, ONE(WEXITED, WEXITED | WNOHANG, WEXITED | WNOWAIT), 0); if (!err) put(" P%d %d %d %d", pidname(i.si_pid), i.si_signo, i.si_code, i.si_status); } }

typedef void (*op)(void); struct row { op f; int w; };
static const struct row files[] = {{f_open, 6}, {f_make, 6}, {f_close, 3}, {f_dup, 2}, {f_read, 6}, {f_write, 8}, {f_readv, 2}, {f_writev, 2}, {f_seek, 4}, {f_trunc, 4}, {f_falloc, 4}, {f_rename, 5}, {f_link, 3}, {f_symlink, 2}, {f_readlink, 1}, {f_unlink, 3}, {f_mkdir, 3}, {f_mknod, 1}, {f_chmod, 2}, {f_chown, 2}, {f_utimes, 1}, {f_stat, 5}, {f_access, 2}, {f_list, 2}, {f_xattr, 5}, {f_copy, 4}, {f_fcntl, 4}, {f_sync, 1}, {f_dir, 2}, {f_memfd, 1}, {f_ioctl, 1}, {f_statfs, 1}, {m_map, 2}, {m_touch, 2}, {m_sync, 1}, {0}};
static const struct row memory[] = {{m_map, 10}, {m_mapany, 1}, {m_unmap, 4}, {m_protect, 6}, {m_remap, 5}, {m_advise, 5}, {m_sync, 3}, {m_touch, 12}, {m_fill, 8}, {m_brk, 1}, {m_incore, 1}, {m_vm, 3}, {m_maps, 2}, {f_make, 3}, {f_memfd, 2}, {f_write, 3}, {f_read, 3}, {f_trunc, 3}, {f_falloc, 2}, {f_close, 1}, {0}};
static const struct row pipes[] = {{p_pipe, 6}, {f_read, 7}, {f_write, 8}, {f_readv, 2}, {f_writev, 2}, {p_size, 3}, {p_tee, 3}, {p_vmsplice, 3}, {f_copy, 5}, {p_poll, 4}, {p_select, 2}, {f_ioctl, 3}, {f_fcntl, 2}, {f_close, 3}, {f_dup, 1}, {p_fifo, 2}, {f_make, 2}, {f_seek, 1}, {f_stat, 1}, {0}};
static const struct row nets[] = {{n_socket, 5}, {n_pair, 5}, {n_tcp, 3}, {n_bind, 5}, {n_listen, 3}, {n_connect, 5}, {n_accept, 4}, {n_name, 3}, {n_send, 8}, {n_recv, 8}, {n_sendmsg, 5}, {n_recvmsg, 5}, {n_shut, 3}, {n_opt, 6}, {f_read, 2}, {f_write, 2}, {p_poll, 4}, {f_ioctl, 2}, {f_fcntl, 1}, {f_close, 3}, {f_dup, 1}, {0}};
static const struct row events[] = {{e_make, 8}, {e_ctl, 9}, {e_wait, 8}, {e_event, 6}, {e_timer, 4}, {e_watch, 4}, {e_notes, 4}, {p_poll, 4}, {p_select, 2}, {p_pipe, 4}, {n_pair, 2}, {f_write, 4}, {f_read, 3}, {f_make, 3}, {f_unlink, 2}, {f_rename, 2}, {s_kill, 2}, {f_close, 3}, {f_dup, 1}, {f_fcntl, 1}, {0}};
static const struct row signals[] = {{s_kill, 10}, {s_mask, 6}, {s_pending, 4}, {s_wait, 4}, {s_action, 5}, {s_suspend, 2}, {s_stack, 2}, {s_timer, 6}, {s_futex, 8}, {s_sleep, 2}, {e_make, 1}, {f_read, 1}, {0}};
static const struct row procs[] = {{x_wait, 10}, {x_prctl, 3}, {x_group, 4}, {x_limit, 3}, {x_sched, 3}, {x_ids, 4}, {x_closerange, 1}, {x_pidfd, 3}, {s_kill, 3}, {s_action, 1}, {f_make, 2}, {f_write, 2}, {f_seek, 1}, {f_read, 2}, {p_pipe, 1}, {m_map, 2}, {m_touch, 3}, {m_fill, 2}, {f_dir, 1}, {0}};
static const struct row *areas[] = {files, memory, pipes, nets, events, signals, procs, 0}; static const char *anames[] = {"files", "memory", "pipes", "sockets", "events", "signals", "processes", "all"};
static int forks[] = {0, 12, 25, 25, 25, 25, 6, 12}; // one call in so many starts a child
static op pickop(void) { const struct row *t = areas[area]; if (!t) t = areas[to(7)]; int all = 0; for (int k = 0; t[k].f; k++) all += t[k].w; int x = to(all); for (int k = 0;; k++) if ((x -= t[k].w) < 0) return t[k].f; }

// a sequence begins with things to work on
static void a_dir(void) { S("sx=d", mkdir, "d", 0755); }
static void a_map(void) { u a = ARENA + to(8) * PG; S("pxxxdx=d", mmap, a, (4 + to(12)) * PG, 3, MAP_FIXED | MAP_ANONYMOUS | (in(3) ? MAP_SHARED : MAP_PRIVATE), -1, 0); }
static void a_text(void) { S("dpx=d", write, 3, IN + to(100), 1 + to(20000)); }
static void a_child(void) { int p = fork(); if (!p) _exit(3); siginfo_t i; while (waitid(P_PID, p, &i, WEXITED | WNOWAIT) && errno == EINTR) {} if (nkids < 8) kids[nkids++] = p; put("child P%d", pidname(p)); }
static const op begin[8][5] = {{f_make, a_text, a_dir, f_make}, {a_map, m_fill, a_map, f_make, a_text}, {p_pipe, p_pipe, f_make, a_text}, {n_pair, n_tcp, n_socket}, {e_make, e_make, p_pipe, e_make}, {s_action}, {a_child, f_make}, {f_make, p_pipe, n_pair, a_map}};
static int kept(int i) { return !keeping || keep[i / 64] >> (i % 64) & 1; }
static void run(int from, int end); static char **env0;
static int body(int i, int end) { // a child does the calls that follow, to its own end, while the parent waits; then the parent goes on behind them
  int n = 1 + to(8), how = to(10), end_ = to(12); if (n > end - i - 1) n = end - i - 1; long fl = ONE(0, 0, 0, 0, CLONE_FILES, CLONE_FS, CLONE_FILES | CLONE_FS, CLONE_PARENT_SETTID, CLONE_THREAD, CLONE_SIGHAND, CLONE_NEWNS | CLONE_FS, CLONE_NEWUSER | CLONE_FS);
  if (!kept(i)) return n; // its calls are done by the parent instead
  static int tid; put("%d ", i); int p;
  if (how < 7) { fl = 0; p = fork(); if (!p) put("fork\n"); } else { p = (int)syscall(SYS_clone, fl | (in(9) ? 0 : SIGCHLD), 0, &tid, 0, 0); if (p < 0) { put("clone(%lx) = E%d\n", fl, errno); return n; } if (!p) put("clone(%lx)\n", fl); }
  if (p < 0) { put("fork = E%d\n", errno); return n; }
  if (!p) { nkids = 0; run(i + 1, i + 1 + n); put("  child ends %d\n", end_); if (end_ == 0) kill(getpid(), SIGKILL); if (end_ == 1) { signal(SIGTERM, SIG_DFL); sigset_t s; sigemptyset(&s); sigaddset(&s, SIGTERM); sigprocmask(SIG_UNBLOCK, &s, 0); kill(getpid(), SIGTERM); }
    if (end_ == 2 || end_ == 3) { char *a[] = {"fuzz", "again", "x y", "", 0}, *e[] = {"A=1", "B=", 0}; execve(end_ == 2 ? "/proc/self/exe" : "/fuzz", a, e); put("  exec E%d\n", errno); } _exit(end_ * 7); }
  if (nkids < 8) kids[nkids++] = p; siginfo_t s; s.si_pid = 0; for (int k = 0; k < 400 && !(waitid(P_PID, p, &s, WEXITED | WNOWAIT | __WALL) == 0 && s.si_pid); k++) if (errno != EINTR) break;
  put("%d parent goes on, child P%d", i, pidname(p)); told(); put("\n"); return n;
}
static void run(int from, int end) {
  for (int i = from; i < end; i++) {
    rs = mix(mix(seed * 1000003 + area) + i); L->at = i;
    if (forks[area] && i > 4 && in(forks[area])) { int n = body(i, end); if (kept(i)) i += n; continue; }
    op f = i < 5 && begin[area][i] ? begin[area][i] : pickop(); if (!kept(i)) continue;
    put("%d ", i); f(); put("\n");
  }
}
// a program started in a child looks at what it was given
static int again(int c, char **v) {
  int f = open("/run/log", O_RDWR); if (f < 0 || mmap((void *)LOG, LOGN, 3, MAP_SHARED | MAP_FIXED, f, 0) == MAP_FAILED) return 99; close(f); logging = 1; put("  again %d", c); for (int k = 0; k < c; k++) put(" '%s'", v[k]); for (char **e = environ; *e; e++) put(" %s", *e);
  sigset_t s; sigprocmask(0, 0, &s); put(" mask %lx ignored", *(u *)&s); for (int k = 1; k < 65; k++) { struct sigaction a; if (!sigaction(k, 0, &a) && a.sa_handler != SIG_DFL) put(" %d", k); } put(" open"); for (int k = 0; k < 64; k++) if (fcntl(k, F_GETFD) >= 0) put(" %d", k); put(" ids %d %d %d", getuid(), geteuid(), getgid()); put("\n"); return 33;
}
// what is left when a sequence is over: the files, the descriptors, the memory
static int leaf(const char *p, const struct stat *s, int t, struct FTW *w) { (void)s; (void)w; return t == FTW_DP ? rmdir(p) : unlink(p); }
static void final(void) {
  put("END files"); static const char *n[] = {"a", "b", "c", "d", "d/a", "d/b", "e", "e/d", "e/d/a", "s", "t", "p", "d/s"}; if (chdir(home)) {} static b t[1 << 16];
  for (u k = 0; k < N(n); k++) { struct stat s; if (lstat(n[k], &s)) continue; put(" %s", n[k]); say_stat(&s); if (S_ISREG(s.st_mode)) { int f = open(n[k], O_RDONLY | O_NOFOLLOW); if (f >= 0) { u h = 0; long r; for (int i = 0; i < 40 && (r = read(f, t, sizeof t)) > 0; i++) h = mix(h ^ sum(t, r)); put(" %08lx", h & 0xffffffff); close(f); } } }
  put("\nEND open"); for (int k = 3; k < 24; k++) { int f = fcntl(k, F_GETFL); if (f < 0) continue; put(" %d:%x:%d:%ld", k, f, fcntl(k, F_GETFD), (long)lseek(k, 0, SEEK_CUR)); }
  put("\nEND memory"); for (u k = 0; k < APAGES; k++) { u a = ARENA + k * PG; touching = 1; if (!sigsetjmp(back, 1)) { u h = sum((void *)a, PG) & 0xffff; touching = 0; put(" %lu:%lx", k, h); } else { touching = 0; if (why_code != SEGV_MAPERR) put(" %lu:%d.%d", k, why_no, why_code); } } put("\n"); m_maps(); put("\n");
}
static void ready(void) { // the same places in every process of a sequence
  mmap((void *)OUT, OUTN, 3, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED, -1, 0); mmap((void *)IN, INN, 3, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED, -1, 0); mmap((void *)EDGE, 2 * PG, 3, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED, -1, 0); munmap((void *)(EDGE + PG), PG);
  u x = 42; for (u k = 0; k < INN / 8; k++) ((u *)IN)[k] = x = mix(x); mprotect((void *)IN, INN, PROT_READ); memset((void *)EDGE, 'e', PG); memset(longname, 'n', 256); memset(longpath, 'q', 4500); for (int k = 200; k < 4500; k += 200) longpath[k] = '/';
}
static void handlers(void) { struct sigaction a = {.sa_sigaction = on_sig, .sa_flags = SA_SIGINFO | SA_NODEFER}; for (int s = 1; s < 65; s++) if (s != SIGKILL && s != SIGSTOP && s != SIGCONT && s != SIGTSTP && s != SIGTTIN && s != SIGTTOU && s != 32 && s != 33) sigaction(s, &a, 0); }
static void settle(u id) { // user, folder
  static char h[64]; home = h; me_root = !(id % 3 == 0); on_disk = id % 4 >= 2; snprintf(h, 64, "%s/w%lu", on_disk ? "/disk" : "/tmp", id); mkdir(h, 0777); chmod(h, 0777); if (chdir(h)) put("NO FOLDER %d\n", errno); umask(022); { struct rlimit m = {1024, 4096}; setrlimit(RLIMIT_NOFILE, &m); } port0 = 2000 + (id * 16) % 50000;
  for (int k = 3; k < 1024; k++) close(k); int z = open("/dev/null", O_RDWR); dup2(z, 0); dup2(z, 1); dup2(z, 2); close(z);
  if (!me_root) { if (chown(h, 1000, 1000)) {} if (syscall(SYS_setgroups, 0, 0) || setresgid(1000, 1000, 1000) || setresuid(1000, 1000, 1000)) put("NO USER\n"); prctl(PR_SET_DUMPABLE, 1); }
}
static void sweep(const char *h) { umount2(h, MNT_DETACH); chmod(h, 0777); nftw(h, leaf, 30, FTW_DEPTH | FTW_PHYS); }

static u unique;
// one sequence in a process of its own; what it said is in the log. 1 when it had to be killed, 2 when even that did not help
static int once(void) {
  L->n = 0; L->at = -1; static char h[64]; u id = seed * 12 + 0; unique++; (void)id;
  int p = fork(); if (!p) { setsid(); logging = 1; ready(); handlers(); settle(seed); run(0, ncalls); final(); _exit(0); }
  double t0 = now(); int st = 0, late = 0; if (p < 0) { printf("NO FORK %d\n", errno); return 1; }
  for (;;) { int r = waitpid(p, &st, WNOHANG); if (r == p) break; double t = now() - t0; if (t > 10 && !late) { late = 1; L->t[L->n] = 0; kill(-p, SIGKILL); kill(p, SIGKILL); } if (t > 25) { printf("CANNOT BE KILLED seed %lu call %d\n", seed, L->at); fflush(stdout); return 2; } usleep(t < 0.02 ? 200 : 3000); }
  kill(-p, SIGKILL); while (waitpid(-1, 0, WNOHANG) > 0) {} L->t[L->n] = 0; if (late) { L->n += sprintf(L->t + L->n, "\nHUNG in call %d\n", L->at); } else if (st) L->n += sprintf(L->t + L->n, "\nENDED %x in call %d\n", st, L->at);
  L->t[L->n] = 0; snprintf(h, 64, "%s/w%lu", seed % 4 >= 2 ? "/disk" : "/tmp", seed); sweep(h); return late;
}
static long meminfo(const char *w) { static char t[8192]; int f = open("/proc/meminfo", O_RDONLY); long n = read(f, t, 8191); close(f); t[n > 0 ? n : 0] = 0; char *p = strstr(t, w); return p ? atol(p + strlen(w)) : -1; }
static void unhex(const char *h) { keeping = 1; memset(keep, 0, sizeof keep); int n = strlen(h); for (int k = 0; k < n; k++) { int c = h[n - 1 - k], v = c <= '9' ? c - '0' : c - 'a' + 10; keep[k / 16] |= (u)v << (k % 16 * 4); } }
// what one numbered call of the log said, all its lines, with the number itself left out
static u answer(int i, char *copy) { char w[16]; int n = sprintf(w, "%d ", i); u h = 0; *copy = 0; for (char *l = L->t; *l;) { char *e = strchr(l, '\n'); if (!e) e = l + strlen(l); if (!strncmp(l, w, n) || (i < 0 && !strncmp(l, "END", 3)) || !strncmp(l, "HUNG", 4) || !strncmp(l, "ENDED", 5) || !strncmp(l, "DIED", 4)) { h = mix(h ^ sum(l, e - l)); int k = e - l; if (k > 300) k = 300; if (!*copy) { memcpy(copy, l, k); copy[k] = 0; } } if (!*e) break; l = e + 1; } return h; }
static void cut(int last) { // each run of kept calls of a length left out once; run.py asks two kernels and goes on with what both still tell apart
  int at[4096], n = 0; for (int i = 0; i < ncalls; i++) if (i != last && kept(i)) at[n++] = i; u all[64]; memcpy(all, keep, sizeof keep); char c[400];
  once(); printf("CUT - %016lx %s\n", answer(last, c), c); int step = n > 1 ? (n + 1) / 2 : 1; for (int tries = 0; n && tries < 400; step = step > 1 ? (step + 1) / 2 : 0) { if (!step) break; for (int k = 0; k < n; k += step, tries++) { memcpy(keep, all, sizeof keep); for (int j = k; j < k + step && j < n; j++) keep[at[j] / 64] &= ~(1ul << at[j] % 64); once(); printf("CUT %d-%d %016lx %s\n", at[k], at[k + step - 1 < n ? k + step - 1 : n - 1], answer(last, c), c); fflush(stdout); } }
}

// ---- storm: everybody at once
static void *thread(void *x) { rs = (u)x; for (;;) { op f = pickop(); f(); if (in(200)) sched_yield(); } return 0; }
static volatile u *made; // how many calls, counted by all
static void *counted(void *x) { rs = (u)x; for (;;) { for (int k = 0; k < 64; k++) { op f = pickop(); if (f == x_closerange || f == s_action) continue; f(); } __atomic_fetch_add(made, 64, __ATOMIC_RELAXED); } return thread(0); }
static int alive(void) { // it still answers: a file, a child, a pipe
  int p[2]; char c = 0; if (pipe(p)) return 1; int k = fork(); if (!k) { int f = open("/tmp/alive", O_CREAT | O_RDWR, 0600); if (f < 0 || pwrite(f, "x", 1, 0) != 1 || pread(f, &c, 1, 0) != 1 || c != 'x') _exit(1); _exit(write(p[1], "y", 1) != 1); } int st = 1; if (k < 0) { close(p[0]); close(p[1]); return 2; } if (read(p[0], &c, 1) != 1 || c != 'y') return 3; waitpid(k, &st, 0); close(p[0]); close(p[1]); return st;
}
static void storms(int rounds, int ms) {
  made = mmap(0, PG, 3, MAP_SHARED | MAP_ANONYMOUS, -1, 0); u first = seed;
  for (int r = 0; r < rounds; r++) {
    seed = first + r % 4; // the same four again and again: what is lost each time adds up
    rs = mix(seed * 77 + area); int np = 1 + to(6), nt = 1 + to(4); int ps[8]; u was = *made; printf("STORM %s seed %lu round %d: %d processes of %d threads\n", anames[area], seed, r, np, nt); fflush(stdout);
    for (int k = 0; k < np; k++) { u s0 = rnd(); int p = ps[k] = fork(); if (!p) { setsid(); storm = 1; ready(); handlers(); settle(seed); handlers(); struct itimerval t = {{0, 20000}, {0, 20000}}; setitimer(ITIMER_REAL, &t, 0); struct rlimit m = {512ul << 20, 512ul << 20}; setrlimit(RLIMIT_AS, &m); 
        for (int j = 0; j < 6; j++) if (in(2)) { int q = fork(); if (!q) { rs = mix(s0 + j); break; } } // relatives share what is open
        for (int j = 1; j < nt; j++) { pthread_t h; pthread_create(&h, 0, counted, (void *)mix(s0 + 100 * getpid() * 0 + j)); } counted((void *)mix(s0 ^ rs)); } }
    L->n = 0; double t0 = now(); int tick = 0; while (now() - t0 < ms / 1e3) { usleep(100000); int a = alive(); if (a && a != 2) printf("NOT ALIVE %d\n", a); if ((int)(now() - t0) != tick) { tick = (int)(now() - t0); printf("alive %d s, %lu calls\n", tick, *made - was); fflush(stdout); } }
    for (int k = 0; k < np; k++) kill(-ps[k], SIGKILL), kill(ps[k], SIGKILL); // and those that made a session of their own
    kill(-1, SIGKILL); int left = 0; t0 = now(); for (;;) { int w = waitpid(-1, 0, WNOHANG); if (w < 0) break; if (w == 0) { if (now() - t0 > 20) { left = 1; break; } usleep(1000); } }
    if (left) printf("SOME CANNOT BE KILLED\n"); char h[64]; snprintf(h, 64, "%s/w%lu", seed % 4 >= 2 ? "/disk" : "/tmp", seed); sweep(h); sync(); int f = open("/proc/sys/vm/drop_caches", O_WRONLY); if (f >= 0) { if (write(f, "3", 1)) {} close(f); } usleep(200000);
    fwrite(L->t, 1, L->n < 3000 ? L->n : 3000, stdout); fflush(stdout); syscall(1337, 9); // with the word `stray` this kernel says what it holds
    printf("\nROUND %d calls %lu free %ld slab %ld shmem %ld files %ld\n", r, *made - was, meminfo("MemAvailable:"), meminfo("Slab:"), meminfo("Shmem:"), ({ char t[64] = ""; int f = open("/proc/sys/fs/file-nr", 0); if (read(f, t, 63)) {} close(f); atol(t); })); fflush(stdout);
  }
}

// ---- pairs: programs that work together, with an end that is known beforehand. Whoever is still there after 20 s waits for a wake-up that was lost
static int bad(const char *f, ...) { va_list v; va_start(v, f); printf("WRONG "); vprintf(f, v); printf("\n"); fflush(stdout); va_end(v); return 1; }
struct shared { volatile u x[64]; volatile u done; pthread_mutex_t m; volatile uint32_t f; };
static struct shared *sh;
static int full(int f, void *p, u n, int how) { u k = 0; while (k < n) { if (how == 1) { struct pollfd q = {f, POLLIN, 0}; poll(&q, 1, -1); } if (how == 2) { int e = epoll_create1(0); struct epoll_event v = {EPOLLIN, {0}}; epoll_ctl(e, EPOLL_CTL_ADD, f, &v); while (epoll_wait(e, &v, 1, -1) < 0) {} close(e); } long r = read(f, (b *)p + k, n - k); if (r == 0) return 1; if (r < 0) { if (errno == EINTR || errno == EAGAIN) continue; return 2; } k += r; } return 0; }
static int all_(int f, const void *p, u n) { u k = 0; while (k < n) { long r = write(f, (b *)p + k, n - k); if (r < 0) { if (errno == EINTR) continue; if (errno == EAGAIN) { struct pollfd q = {f, POLLOUT, 0}; poll(&q, 1, -1); continue; } return 2; } k += r; } return 0; }
static int stream(int kind) { // bytes in order through a pipe or a socket, chunks of any size
  int f[2], how = to(3), size = ONE(4096, 65536, 8192); u total = 20000 + to(400000), wc = 1 + to(in(2) ? 9000 : 200), rc = 1 + to(in(2) ? 9000 : 200); if (wc < 100 || rc < 100) total /= 20;
  if (kind == 0) { if (pipe2(f, in(3) ? O_NONBLOCK : 0)) return 9; fcntl(f[1], F_SETPIPE_SZ, size); } else if (kind == 1) { int q[2]; if (socketpair(AF_UNIX, SOCK_STREAM, 0, q)) return 9; f[0] = q[0]; f[1] = q[1]; } else { int l = socket(AF_INET, SOCK_STREAM, 0); struct sockaddr_in a = {.sin_family = AF_INET, .sin_addr = {htonl(INADDR_LOOPBACK)}}; socklen_t n = 16; if (bind(l, (void *)&a, 16) || listen(l, 2) || getsockname(l, (void *)&a, &n)) return 9; f[1] = socket(AF_INET, SOCK_STREAM, 0); if (connect(f[1], (void *)&a, 16)) return 9; f[0] = accept(l, 0, 0); close(l); if (f[0] < 0) return 9; }
  static b w[9001], r[9001]; int p = fork(); if (!p) { close(f[0]); for (u k = 0; k < total;) { u n = wc < total - k ? wc : total - k; for (u i = 0; i < n; i++) w[i] = (b)((k + i) * 31 + ((k + i) >> 8)); if (all_(f[1], w, n)) _exit(1); k += n; if (in(50)) sched_yield(); } _exit(0); }
  close(f[1]); u k = 0; while (k < total) { u n = rc < total - k ? rc : total - k; int e = full(f[0], r, n, how); if (e) return bad("stream kind %d: ended after %lu of %lu (%d)", kind, k, total, e); for (u i = 0; i < n; i++) if (r[i] != (b)((k + i) * 31 + ((k + i) >> 8))) return bad("stream kind %d: byte %lu of %lu is another", kind, k + i, total); k += n; } if (full(f[0], r, 1, 1) != 1) return bad("stream kind %d: more came than was sent", kind); int st; waitpid(p, &st, 0); return st ? bad("stream kind %d: the writer failed", kind) : 0;
}
static int pingpong(void) { // one byte there, one back: each wake-up counts, and none may be lost
  int x[2], y[2], n = 300 + to(3000), how = to(3); char c = 0; if (in(2)) { if (pipe(x) || pipe(y)) return 9; } else { int q[2]; if (socketpair(AF_UNIX, SOCK_STREAM, 0, q)) return 9; x[0] = q[0]; x[1] = q[1]; y[0] = dup(q[1]); y[1] = dup(q[0]); }
  int p = fork(); if (!p) { for (int k = 0; k < n; k++) { if (full(x[0], &c, 1, how)) _exit(1); if (write(y[1], &c, 1) != 1) _exit(2); } _exit(0); } for (int k = 0; k < n; k++) { char d = (char)k; if (write(x[1], &d, 1) != 1) return 8; if (full(y[0], &c, 1, how)) return bad("pingpong: end at %d", k); if (c != d) return bad("pingpong: %d came back as %d", d, c); } int st; waitpid(p, &st, 0); return st ? bad("pingpong %x", st) : 0; }
static void lock_(volatile uint32_t *f) { uint32_t z = 0; if (__atomic_compare_exchange_n(f, &z, 1, 0, __ATOMIC_ACQUIRE, __ATOMIC_RELAXED)) return; while (__atomic_exchange_n(f, 2, __ATOMIC_ACQUIRE)) syscall(SYS_futex, f, FUTEX_WAIT, 2, 0, 0, 0); }
static void unlock_(volatile uint32_t *f) { if (__atomic_exchange_n(f, 0, __ATOMIC_RELEASE) == 2) syscall(SYS_futex, f, FUTEX_WAKE, 1, 0, 0, 0); }
static int futexes(void) { int n = 2 + to(5), k = 500 + to(3000); int ps[8]; for (int i = 0; i < n; i++) if (!(ps[i] = fork())) { for (int j = 0; j < k; j++) { lock_(&sh->f); sh->x[0]++; if (in(40)) sched_yield(); unlock_(&sh->f); } _exit(0); } for (int i = 0; i < n; i++) waitpid(ps[i], 0, 0); return sh->x[0] != (u)n * k ? bad("futexes: %lu, not %lu", sh->x[0], (u)n * k) : 0; }
static int appends(void) { const char *f = to(2) ? "/disk/app" : "/tmp/app"; int n = 2 + to(4), k = 50 + to(200), l = 10 + to(300); int ps[8]; unlink(f); for (int i = 0; i < n; i++) if (!(ps[i] = fork())) { int h = open(f, O_CREAT | O_WRONLY | O_APPEND, 0600); char t[400]; for (int j = 0; j < k; j++) { memset(t, 'a' + i, l); t[l - 1] = '\n'; if (write(h, t, l) != l) _exit(1); } _exit(0); } int fail = 0, st; for (int i = 0; i < n; i++) waitpid(ps[i], &st, 0), fail |= st; if (fail) return bad("appends %x", fail); FILE *h = fopen(f, "r"); char t[500]; int c = 0; while (fgets(t, 500, h)) { c++; if ((int)strlen(t) != l) { fclose(h); return bad("appends: a line of %d, not %d", (int)strlen(t), l); } for (int j = 1; j < l - 1; j++) if (t[j] != t[0]) { fclose(h); return bad("appends: a mixed line"); } } fclose(h); unlink(f); return c != n * k ? bad("appends: %d lines, not %d", c, n * k) : 0; }
static int renames(void) { const char *d = to(2) ? "/disk" : "/tmp"; char x[40], y[40]; sprintf(x, "%s/rn", d); sprintf(y, "%s/rn2", d); int h = open(x, O_CREAT | O_RDWR | O_TRUNC, 0600); if (write(h, "00000000", 8) != 8) return 9; close(h); int k = 200 + to(600), p = fork(); if (!p) { for (int i = 0; i < k; i++) { char t[9]; sprintf(t, "%08d", i); int g = open(y, O_CREAT | O_RDWR | O_TRUNC, 0600); if (g < 0 || write(g, t, 8) != 8) _exit(1); close(g); if (rename(y, x)) _exit(2); } sh->done = 1; _exit(0); } int was = 0; while (!sh->done) { char t[9] = ""; h = open(x, O_RDONLY); if (h < 0) return bad("renames: the name was gone, E%d", errno); long r = read(h, t, 8); close(h); if (r != 8) return bad("renames: %ld bytes", r); if (atoi(t) < was) return bad("renames: back from %d to %d", was, atoi(t)); was = atoi(t); if (waitpid(p, &h, WNOHANG) == p && h) return bad("renames: writer %x", h); } waitpid(p, 0, 0); unlink(x); return 0; }
// one thread takes a page away and puts another there; once it has said so, nobody may see the old one
static volatile b *tp; static volatile int stage; static volatile int ended; static int tway;
static __thread int fell;
static void *looker(void *a) { (void)a; while (!ended) { int s = __atomic_load_n(&stage, __ATOMIC_SEQ_CST); if (s & 1) continue; touching = 1; volatile b v = 0; fell = 0; if (!sigsetjmp(back, 1)) { v = *tp; touching = 0; } else { touching = 0; fell = 1; } if (__atomic_load_n(&stage, __ATOMIC_SEQ_CST) != s) continue; if (!fell && v != (b)(s >> 1)) { __atomic_store_n(&sh->x[5], 1 + s * 1000 + v, __ATOMIC_SEQ_CST); return 0; } if (fell && tway != 9) { __atomic_store_n(&sh->x[6], 1 + s, __ATOMIC_SEQ_CST); return 0; } } return 0; }
static int swaps(void) {
  handlers(); tway = to(4); tp = mmap(0, PG, 3, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0); u other = (u)mmap(0, PG, 3, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0); int n = 1 + to(3), k = tway == 3 ? 100 + to(300) : 300 + to(1500); /* a fork each time is slow */ pthread_t t[4]; for (int i = 0; i < n; i++) pthread_create(&t[i], 0, looker, 0);
  for (int i = 1; i < k && !sh->x[5] && !sh->x[6]; i++) { __atomic_store_n(&stage, 2 * i - 1, __ATOMIC_SEQ_CST); b v = (b)i; int e = 0;
    if (tway == 0) e = mmap((void *)tp, PG, 3, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED, -1, 0) == MAP_FAILED, *tp = v; else if (tway == 1) e = madvise((void *)tp, PG, MADV_DONTNEED), *tp = v; else if (tway == 2) { e = mmap((void *)other, PG, 3, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED, -1, 0) == MAP_FAILED; *(b *)other = v; e |= mremap((void *)other, PG, PG, MREMAP_MAYMOVE | MREMAP_FIXED, tp) == MAP_FAILED; } else { int q = fork(); if (!q) { *tp = 0xee; _exit(0); } *tp = v; if (q > 0) waitpid(q, 0, 0); }
    if (e) { ended = 1; bad("swaps %d: E%d", tway, errno); break; } __atomic_store_n(&stage, 2 * i, __ATOMIC_SEQ_CST); if (in(3)) for (volatile int z = 0; z < 300; z++); }
  ended = 1; for (int i = 0; i < n; i++) pthread_join(t[i], 0); if (sh->x[5]) return bad("swaps %d: stage %lu showed %lu", tway, (sh->x[5] - 1) / 1000, (sh->x[5] - 1) % 1000); if (sh->x[6]) return bad("swaps %d: a page that is there was not there at stage %lu", tway, sh->x[6] - 1); return 0;
}
static int tokens(void) { int e = eventfd(0, in(2) ? EFD_SEMAPHORE : 0), n = 1 + to(3), k = 200 + to(1000), ps[8]; for (int i = 0; i < n; i++) if (!(ps[i] = fork())) { for (int j = 0; j < k; j++) { u one = 1; if (write(e, &one, 8) != 8) _exit(1); if (in(30)) sched_yield(); } _exit(0); } u got = 0, v; while (got < (u)n * k) { struct pollfd q = {e, POLLIN, 0}; if (in(2)) poll(&q, 1, -1); if (read(e, &v, 8) != 8) return bad("tokens E%d", errno); got += v; } for (int i = 0; i < n; i++) waitpid(ps[i], 0, 0); return got != (u)n * k ? bad("tokens: %lu, not %lu", got, (u)n * k) : 0; }
static int kidsgo(void) { int k = 30 + to(100); for (int i = 0; i < k; i++) { int c = to(200), p = fork(); if (!p) { if (c & 1) usleep(to(200)); _exit(c); } if (p < 0) return bad("kids: E%d", errno); int st; if (waitpid(p, &st, 0) != p || WEXITSTATUS(st) != c) return bad("kids: %d ended as %x", c, st); } return 0; }
static int shared_file(void) { // pieces of one file written by several, seen through read and through memory
  const char *f = to(2) ? "/disk/sf" : "/tmp/sf"; unlink(f); int h = open(f, O_CREAT | O_RDWR, 0600), n = 2 + to(3), piece = ONE(512, 1000, 4096, 5000), k = 20 + to(60), ps[8]; if (ftruncate(h, (long)n * k * piece)) return 9; b *m = mmap(0, (u)n * k * piece, 3, MAP_SHARED, h, 0); if (m == MAP_FAILED) return bad("shared_file: mmap E%d", errno); int st, fail = 0;
  for (int i = 0; i < n; i++) if (!(ps[i] = fork())) { static b t[5000]; for (int j = 0; j < k; j++) { u at = (u)(j * n + i) * piece; memset(t, 1 + (i * 7 + j) % 250, piece); if (in(2)) { if (pwrite(h, t, piece, at) != piece) _exit(1); } else memcpy(m + at, t, piece); static b r[5000]; if (in(2)) memcpy(r, m + at, piece); else if (pread(h, r, piece, at) != piece) _exit(2); if (memcmp(r, t, piece)) _exit(3); } _exit(0); }
  for (int i = 0; i < n; i++) waitpid(ps[i], &st, 0), fail |= st; if (fail) return bad("shared_file: %x", fail); for (int j = 0; j < n * k; j++) for (int z = 0; z < piece; z++) { b want = 1 + (j % n * 7 + j / n) % 250; if (m[(u)j * piece + z] != want) return bad("shared_file: byte %d of piece %d is %d, not %d", z, j, m[(u)j * piece + z], want); } munmap(m, (u)n * k * piece); close(h); unlink(f); return 0;
}
static void pairs(int count) {
  static const char *n[] = {"pipe", "socketpair", "tcp", "pingpong", "futexes", "appends", "renames", "swaps", "tokens", "kids", "shared_file"}; u first = seed; int wrong = 0; sigset_t chld; sigemptyset(&chld); sigaddset(&chld, SIGCHLD); sigprocmask(SIG_BLOCK, &chld, 0);
  for (int c = 0; c < count; c++) { seed = first + c; rs = mix(seed * 31 + 5); int k = to(N(n)); sh = mmap(0, PG, 3, MAP_SHARED | MAP_ANONYMOUS, -1, 0); printf("PAIR %s seed %lu\n", n[k], seed); fflush(stdout); int p = fork();
    if (!p) { setsid(); sigprocmask(SIG_UNBLOCK, &chld, 0); signal(SIGPIPE, SIG_IGN); int r = 0; switch (k) { case 0: case 1: case 2: r = stream(k); break; case 3: r = pingpong(); break; case 4: r = futexes(); break; case 5: r = appends(); break; case 6: r = renames(); break; case 7: r = swaps(); break; case 8: r = tokens(); break; case 9: r = kidsgo(); break; default: r = shared_file(); } fflush(stdout); _exit(r); }
    
    // nothing else may happen in the machine meanwhile: any other event makes a kernel look around, and then it finds the sleeper it forgot
    double t0 = now(); int st = 0; for (;;) { if (waitpid(p, &st, WNOHANG) == p) break; double left = 20 - (now() - t0); if (left <= 0) { bad("%s seed %lu: still not done after 20 s, a wake-up was lost", n[k], seed); wrong++; kill(-p, SIGKILL); waitpid(p, &st, 0); st = 0; break; } struct timespec w = {(long)left, 1000000}; sigtimedwait(&chld, 0, &w); } kill(-p, SIGKILL); if (st) { wrong++; bad("%s seed %lu ended with %x", n[k], seed, st); } munmap(sh, PG); while (waitpid(-1, 0, WNOHANG) > 0) {} }
  printf("PAIRS %d wrong %d\n", count, wrong);
}

int main(int c, char **v) {
  env0 = environ; if (c > 1 && !strcmp(v[1], "again")) return again(c, v);
  if (getpid() == 1) { // Linux from an image in memory brings its disk driver along; then the same disk is the root on both
    int m = open("/vb.ko", O_RDONLY | O_CLOEXEC); mkdir("/dev", 0755); mount("dev", "/dev", "devtmpfs", 0, 0);
    if (m >= 0) { if (syscall(SYS_finit_module, m, "", 0)) perror("module"); mkdir("/r", 0755); for (int k = 0; k < 200 && mount("/dev/vda", "/r", "ext4", 0, 0); k++) usleep(20000); mount("dev", "/r/dev", "devtmpfs", 0, 0); if (chdir("/r") || mount(".", "/", 0, MS_MOVE, 0) || chroot(".") || chdir("/")) perror("root"); int t = open("/dev/console", O_RDWR); if (t >= 0) { dup2(t, 0); dup2(t, 1); dup2(t, 2); if (t > 2) close(t); } }
    mount("proc", "/proc", "proc", 0, 0); mount("sys", "/sys", "sysfs", 0, 0); mount("run", "/run", "tmpfs", 0, 0); mount("tmp", "/tmp", "tmpfs", 0, "size=64m"); chmod("/tmp", 01777); mkdir("/disk", 0777); chmod("/disk", 0777);
    struct ifreq_ { char n[16]; short f; char p[22]; } q = {"lo", 0x49, {0}}; int s = socket(AF_INET, SOCK_DGRAM, 0); ioctl(s, 0x8914, &q); close(s); signal(SIGPIPE, SIG_IGN);
    int p = fork(); if (p) { int st; while (waitpid(-1, &st, 0) != p) {} printf("FUZZ-ENDS %x\n", st); fflush(stdout); tcdrain(1); usleep(100000); reboot(RB_POWER_OFF); reboot(RB_AUTOBOOT); for (;;) pause(); }
  }
  setvbuf(stdout, 0, _IOFBF, 1 << 16); int lf = open("/run/log", O_CREAT | O_RDWR, 0666); if (lf < 0 || ftruncate(lf, LOGN)) perror("log"); fchmod(lf, 0666); if (mmap((void *)LOG, LOGN, 3, MAP_SHARED | MAP_FIXED, lf, 0) == MAP_FAILED) perror("log"); close(lf);
  if (c > 2) for (u k = 0; k < N(anames); k++) if (!strcmp(anames[k], v[2])) area = k; printf("FUZZ-STARTS"); for (int k = 1; k < c; k++) printf(" %s", v[k]); printf("\n"); fflush(stdout); double t0 = now();
  if (c > 5 && !strcmp(v[1], "seq")) { u first = atol(v[3]); int n = atoi(v[4]), say = c > 6; ncalls = atoi(v[5]); for (int k = 0; k < n; k++) { seed = first + k; int r = once(); printf("SEQ %lu %016lx %lu%s\n", seed, sum(L->t, L->n), (u)L->n, r ? " HUNG" : ""); if (say) { fwrite(L->t, 1, L->n, stdout); printf("SEQEND\n"); } fflush(stdout); if (r == 2) break; } }
  else if (c > 6 && !strcmp(v[1], "cut")) { seed = atol(v[3]); ncalls = atoi(v[4]); unhex(v[6]); cut(atoi(v[5])); }
  else if (c > 5 && !strcmp(v[1], "one")) { seed = atol(v[3]); ncalls = atoi(v[4]); unhex(v[5]); once(); fwrite(L->t, 1, L->n, stdout); }
  else if (c > 5 && !strcmp(v[1], "storm")) { seed = atol(v[3]); storms(atoi(v[4]), atoi(v[5])); }
  else if (c > 3 && !strcmp(v[1], "pairs")) { seed = atol(v[2]); pairs(atoi(v[3])); }
  printf("FUZZ-DONE %.1f s alive %d free %ld\n", now() - t0, alive(), meminfo("MemFree:")); fflush(stdout); return 0;
}
