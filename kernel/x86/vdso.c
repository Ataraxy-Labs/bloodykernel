// Runs inside every program on x86-64: reads the time without entering the kernel. vdso.sh turns it into a table of bytes.
// It counts in the same steps as the kernel (mach_absolute_time in machine.c), so that the two never contradict each other.
typedef unsigned long u; typedef unsigned __int128 W;
struct data { u seq, tick, wall, boot; u pad[4]; u start, speed; unsigned char many; };
extern const volatile struct data time_ __attribute__((visibility("hidden")));
struct ts { long s, n; };
static inline long sys(long nr, long a, void *b) { long r; __asm__ volatile("syscall" : "=a"(r) : "a"(nr), "D"(a), "S"(b) : "rcx", "r11", "memory", "cc"); return r; }
static inline u now(int since_start) {
  u q, v; unsigned lo, hi;
  do { q = time_.seq; __asm__ volatile("lfence; rdtsc; lfence" : "=a"(lo), "=d"(hi) :: "memory"); u t = (u)((W)(((u)hi << 32 | lo) - time_.start) * time_.speed >> 32) * 3 / 125; v = time_.wall + (t - time_.tick) * 125 / 3; if (since_start) v -= time_.boot; } while (q != time_.seq);
  return v;
}
// 11 (CLOCK_TAI) asks the kernel: how far it is ahead can be set
int __vdso_clock_gettime(int id, struct ts *t) {
  if ((unsigned)id > 11 || !(0x0f3 >> id & 1)) return sys(228, id, t);
  u v = now(id != 0 && id != 5); t->s = v / 1000000000; t->n = v % 1000000000; return 0;
}
int __vdso_gettimeofday(struct ts *t, int *z) {
  if (z) return sys(96, (long)t, z); // the zone can be set
  if (t) { u v = now(0); t->s = v / 1000000000; t->n = v % 1000000000 / 1000; }
  return 0;
}
long __vdso_time(long *t) { long s = now(0) / 1000000000; if (t) *t = s; return s; }
int __vdso_clock_getres(int id, struct ts *t) { return sys(229, id, t); }
long __vdso_getcpu(unsigned *c, unsigned *n, void *x) {
  unsigned k = 0, lo, hi;
  if (time_.many == 1) __asm__ volatile("rdtscp" : "=a"(lo), "=d"(hi), "=c"(k)); else if (time_.many) { long r; __asm__ volatile("syscall" : "=a"(r) : "a"(309L), "D"(c), "S"(n), "d"(0L) : "rcx", "r11", "memory", "cc"); return r; }
  if (c) *c = k; if (n) *n = 0; return 0;
}
