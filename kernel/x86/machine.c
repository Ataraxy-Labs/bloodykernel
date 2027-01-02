// What Blood's runtime expects from a C library. Memory is a plain row that is never given back; the rest is refused.
typedef unsigned long u; typedef unsigned char b;
static u used, heap_size;
static int lazy_copy(b *, const b *, u);
// A few bytes go with plain moves that may overlap in the middle: `rep` takes dozens of cycles before its first byte.
typedef u v16 __attribute__((vector_size(16), aligned(1), may_alias)); typedef u u8_ __attribute__((aligned(1), may_alias)); typedef unsigned u4_ __attribute__((aligned(1), may_alias)); typedef unsigned short u2_ __attribute__((aligned(1), may_alias));
static __attribute__((always_inline)) inline void few(b *d, const b *s, u n) { // n <= 128, and it reads everything it needs before it writes over it
  if (n > 64) { v16 a = *(v16 *)s, e = *(v16 *)(s + 16), f = *(v16 *)(s + 32), g = *(v16 *)(s + 48), h = *(v16 *)(s + n - 64), i = *(v16 *)(s + n - 48), j = *(v16 *)(s + n - 32), k = *(v16 *)(s + n - 16);
    *(v16 *)d = a; *(v16 *)(d + 16) = e; *(v16 *)(d + 32) = f; *(v16 *)(d + 48) = g; *(v16 *)(d + n - 64) = h; *(v16 *)(d + n - 48) = i; *(v16 *)(d + n - 32) = j; *(v16 *)(d + n - 16) = k; return; }
  if (n > 32) { v16 a = *(v16 *)s, e = *(v16 *)(s + 16), f = *(v16 *)(s + n - 32), g = *(v16 *)(s + n - 16); *(v16 *)d = a; *(v16 *)(d + 16) = e; *(v16 *)(d + n - 32) = f; *(v16 *)(d + n - 16) = g; return; }
  if (n >= 16) { v16 a = *(v16 *)s, e = *(v16 *)(s + n - 16); *(v16 *)d = a; *(v16 *)(d + n - 16) = e; return; }
  if (n >= 8) { u a = *(u8_ *)s, e = *(u8_ *)(s + n - 8); *(u8_ *)d = a; *(u8_ *)(d + n - 8) = e; return; }
  if (n >= 4) { unsigned a = *(u4_ *)s, e = *(u4_ *)(s + n - 4); *(u4_ *)d = a; *(u4_ *)(d + n - 4) = e; return; }
  if (n >= 2) { u2_ a = *(u2_ *)s, e = *(u2_ *)(s + n - 2); *(u2_ *)d = a; *(u2_ *)(d + n - 2) = e; return; }
  if (n) *d = *s; }
static int copy_on; static void copy_count(u n); // lock=say: how much each processor copies in pieces of more than 256 bytes
static __attribute__((noinline)) void *many_bytes(void *d, const void *s, u n) { void *r = d; if (n > 1 << 19 && lazy_copy(d, s, n)) return r; if (copy_on) copy_count(n);
  // Eight bytes at a time where both lie on eight: a processor is as fast either way, an emulator takes a step for each. Anywhere else a processor is up to eight times slower that way than byte by byte
  if (!(((u)d | (u)s) & 7)) { u k = n >> 3; n &= 7; __asm__ volatile("rep movsq" : "+D"(d), "+S"(s), "+c"(k)::"memory"); few(d, s, n); return r; }
  __asm__ volatile("rep movsb" : "+D"(d), "+S"(s), "+c"(n)::"memory"); return r; }
void *memcpy(void *d, const void *s, u n) { if (n <= 128) { few(d, s, n); return d; } if (n <= 256) { b *x = d; const b *y = s; few(x, y, 128); few(x + 128, y + 128, n - 128); return d; }
  if (n <= 2048 && !copy_on) { b *x = d; const b *y = s; v16 end = *(v16 *)(y + n - 16); u i = 0;
    for (; i + 64 <= n; i += 64) { v16 p = *(v16 *)(y + i), q = *(v16 *)(y + i + 16), v = *(v16 *)(y + i + 32), w = *(v16 *)(y + i + 48); __asm__ volatile("" : "+x"(p), "+x"(q), "+x"(v), "+x"(w)); *(v16 *)(x + i) = p; *(v16 *)(x + i + 16) = q; *(v16 *)(x + i + 32) = v; *(v16 *)(x + i + 48) = w; }
    for (; i + 16 < n; i += 16) { v16 v = *(v16 *)(y + i); __asm__ volatile("" : "+x"(v)); *(v16 *)(x + i) = v; } *(v16 *)(x + n - 16) = end; return d; } // a program's registers, at each change of program: emulators do rep movsb byte by byte
  return many_bytes(d, s, n); }
void *memset(void *d, int c, u n) { void *r = d;
  if (n <= 256) { b *x = d; u w = (b)c * 0x0101010101010101ul; v16 v = {w, w};
    if (n >= 16) { for (u i = 0; i + 16 < n; i += 16) *(v16 *)(x + i) = v; *(v16 *)(x + n - 16) = v; } else if (n >= 8) { *(u8_ *)x = w; *(u8_ *)(x + n - 8) = w; } else if (n >= 4) { *(u4_ *)x = w; *(u4_ *)(x + n - 4) = w; } else if (n >= 2) { *(u2_ *)x = w; *(u2_ *)(x + n - 2) = w; } else if (n) *x = w;
    return r; }
  if (!((u)d & 7)) { u k = n >> 3; n &= 7; __asm__ volatile("rep stosq" : "+D"(d), "+c"(k) : "a"((b)c * 0x0101010101010101ul) : "memory"); } // as in many_bytes
  __asm__ volatile("rep stosb" : "+D"(d), "+c"(n) : "a"(c) : "memory"); return r; }
void kern_words_at(b *d, u skip, const void *s, u n) { memcpy(d + skip, s, n); } void kern_words_from(void *d, const b *s, u skip, u n) { memcpy(d, s + skip, n); }
void *memmove(void *d, const void *s, u n) { if (n <= 128) { few(d, s, n); return d; } if ((u)d - (u)s >= n) return memcpy(d, s, n); b *x = d; const b *y = s; while (n >= 16) { n -= 16; v16 v = *(v16 *)(y + n); *(v16 *)(x + n) = v; } while (n--) x[n] = y[n]; return d; }
int memcmp(const void *p, const void *q, u n) { const b *x = p, *y = q; for (; n--; x++, y++) if (*x != *y) return *x - *y; return 0; }
int bcmp(const void *p, const void *q, u n) { return memcmp(p, q, n); }
u strlen(const char *s) { u n = 0; while (s[n]) n++; return n; }
// Memory of our own: rows of sizes, four to each doubling; what is given back is used for the same size again.
static u row(u n) { if (n < 64) n = 64; u k = 63 - __builtin_clzl(n - 1), q = 1ul << (k - 2); return (k - 5) * 4 + (n - 1 - (1ul << k)) / q; }
static u row_size(u r) { u k = r / 4 + 5; return (1ul << k) + (r % 4 + 1) * (1ul << (k - 2)); }
static void last_words(void); static void hexed(const char *, u); static void *spare[256]; static void locked(void); void kern_said(const char *); static u loose; // bytes in those rows
static void full(u); __attribute__((target("general-regs-only"))) static int salvage(void);
// The machine's memory: its stretches, lowest first. Programs' pages are taken from the bottom of each, highest stretch first (room.blood); ours from the top, lowest first.
struct { u n; struct { u lo, hi; } s[8]; struct { u lo, hi; } small; } mem; // `small`: a piece before 2 MB that were taken whole (huge.blood)
static u *lazy_spare, lazy_spares; // single pages, to be had again
// Bytes too few for a block, between blocks and the end of their page. Written down, because a page can only be put together again when all of it is known to be free (kern_squeeze).
struct bit { u n; struct bit *next; }; static struct bit *crumbs; __attribute__((target("general-regs-only"))) static void crumb(u a, u n) { if (n) { struct bit *x = (void *)a; x->n = n; x->next = crumbs; crumbs = x; } }
__attribute__((target("general-regs-only"))) static void *try(u n, u a) { for (u i = 0; i < mem.n; i++) { if (mem.s[i].hi - mem.s[i].lo < n + a) continue; u p = (mem.s[i].hi - n) & -a; if (p < mem.s[i].lo) continue; crumb(0xffff888000000000ul + p + n, mem.s[i].hi - p - n); mem.s[i].hi = p; used += n; return (void *)(0xffff888000000000ul + p); } return 0; }
__attribute__((target("general-regs-only"))) static void *page(void) { u *q = lazy_spare; if (q) { lazy_spare = (u *)*q; lazy_spares--; return q; } return try(4096, 4096); }
__attribute__((target("general-regs-only"))) static void *take(u n, u a) { void *p = n == 4096 && a == 4096 ? page() : try(n, a); if (p) return p; if (n == 4096 && a == 4096 && salvage() && (p = page())) return p; last_words(); kern_said("the kernel's own memory is full\n"); full(n); __builtin_trap(); }
static void *far(u); static void scraps(u, u);
// The machine's memory is one for programs and for us, but what is left of it may lie in single pages: small blocks are cut from one, big ones are put together by address.
static void *cut(u r) {
  u n = row_size(r); void *p = try(n, 16); if (p) return p;
  if (n > 4096) return far(n);
  b *q = page(); if (!q) return take(n, 16);
  for (u k = 4096 / n - 1; k; k--) { u *x = (u *)(q + k * n); x[2] = (u)spare[r]; spare[r] = x; loose += n; }
  scraps((u)q + 4096 / n * n, 4096 % n); return q;
}
// a block has 16 bytes before it: its row, and how far it was moved to lie straight
static void *get(u n) { locked(); u r = row(n + 16); u *p = spare[r]; if (p) { spare[r] = (void *)p[2]; loose -= row_size(r); } else p = cut(r); p[0] = r; p[1] = 0; return p + 2; }
void *malloc(u n) { return get(n); }
void free(void *p) { if (!p) return; locked(); u *q = (u *)p - 2; if (q[1]) { q = (u *)((b *)p - q[1]) - 2; } u r = q[0]; q[2] = (u)spare[r]; spare[r] = q; loose += row_size(r); }
void *calloc(u n, u m) { void *p = malloc(n * m); memset(p, 0, n * m); return p; }
static u room(void *p) { u *q = (u *)p - 2; if (!q[1]) return row_size(q[0]) - 16; u *o = (u *)((b *)p - q[1]) - 2; return row_size(o[0]) - 16 - q[1]; }
void *realloc(void *p, u n) { if (!p) return malloc(n); u o = room(p); if (n <= o) return p; void *q = malloc(n); memcpy(q, p, o); free(p); return q; }
int posix_memalign(void **o, u a, u n) { if (a <= 16) { *o = malloc(n); return 0; } b *p = malloc(n + a + 16), *q = (b *)(((u)p + a + 15) & -a); ((u *)q)[-2] = 0; ((u *)q)[-1] = q - p; *o = q; return 0; }
// whole pages, always empty: free stretches in a chain by address, each with its length in its first page. Part of a stretch may be given back.
struct run { struct run *next; u n; }; static struct run *runs;
// Large stretches are only addresses until somebody writes there, as on the Mac: the shared kernel keeps tables as long as a file says it is.
// They lie in rows 400 to 509 of the top table, each used once. Reading what was never written finds the one empty page.
#define LAZY 0xffffc80000000000ul
#define LAZY_END 0xffffff0000000000ul
extern u pml4[512]; static u lazy_next = LAZY; static u lazy_live; static b nothing[4096] __attribute__((aligned(4096)));
#define NOSSE __attribute__((target("general-regs-only")))
static void lazy_row(u, u); static int may_lazy(void); static u lazy_turn; static void lazy_changed(void);
NOSSE static u *lazy_at(u at, int make) {
  u *t = pml4;
  for (int s = 39; s > 12; s -= 9) { u *e = t + (at >> s & 511); if (!*e) { if (!make) return 0; b *q = take(4096, 4096); __asm__ volatile("rep stosq" : "+D"(q) : "a"(0), "c"(512ul) : "memory"); *e = (u)(q - 4096) - 0xffff888000000000ul + 3; if (s == 39) lazy_row(at >> 39 & 511, *e); } t = (u *)((*e & -4096ul) + 0xffff888000000000ul); }
  return t + (at >> 12 & 511);
}
NOSSE int lazy_page(u at, u code) {
  if (at < LAZY || at >= lazy_next) return 0;
  // a program's top table was made before the kernel had this row
  u top_; __asm__ volatile("mov %%cr3, %0" : "=r"(top_)); u *mine = (u *)(0xffff888000000000ul + (top_ & 0xffffffffff000ul)) + (at >> 39 & 511), all = pml4[at >> 39 & 511]; if (!*mine && all) { *mine = all; return 1; }
  // who writes to it without the lock has asked whether that may be, so this processor only still remembers the empty page that was there before
  if (!may_lazy()) { u *e = code & 2 ? lazy_at(at, 0) : 0; if (!e || !(*(volatile u *)e & 2)) return 0; __asm__ volatile("invlpg (%0)" :: "r"(at) : "memory"); return 1; }
  u *e = lazy_at(at, 1);
  if (!(code & 2)) { if (*e) return 0; *e = ((u)nothing - 0xffffffff80000000ul) | 0x101; return 1; }
  if (*e & 2) return 0;
  u *q = take(4096, 4096);
  lazy_live++; int shown = *e & 1; u *d = q; __asm__ volatile("rep stosq" : "+D"(d) : "a"(0), "c"(512ul) : "memory");
  *e = ((u)q - 0xffff888000000000ul) | 0x103; __asm__ volatile("invlpg (%0)" :: "r"(at) : "memory"); if (shown) lazy_changed(); return 1;
}
// Whether the page of a long table that `at` lies in has come into being. Who has not got the lock has to ask before it reads there, for it can't make one (may_lazy). What is there stays
// as long as the table does, so a yes holds while the table is held; a no only means that nobody has put anything on that page yet.
// 1: it may be read, 3: written too. Where so far somebody only looked lies the one empty page.
// A page may also have gone and come back as another one (lazy_drop). This processor forgets the old one when it next takes the lock; until then the answer is no.
static int lazy_behind(void);
int kern_there(u at) { if (at < LAZY || at >= LAZY_END) return 3; if (lazy_behind()) return 0; u *e = lazy_at(at, 0); return e ? *(volatile u *)e & 3 : 0; }
// A long table copied into a new one: only the pages that are there.
static int lazy_copy(b *d, const b *s, u n) {
  if ((u)s < LAZY || (u)s >= LAZY_END || (u)d < LAZY || (u)d >= LAZY_END || ((u)s | (u)d) & 4095) return 0;
  for (u i = 0; i < n;) {
    u *e = lazy_at((u)s + i, 0), *o = lazy_at((u)d + i, 0); u k = n - i < 4096 ? n - i : 4096;
    if ((e && *e & 2) || (o && *o & 2)) memcpy(d + i, s + i, k);
    i += k;
  }
  return 1;
}
NOSSE static void lazy_drop(u at, u n) {
  for (u end = at + n; at < end;) {
    u *e = lazy_at(at, 0); if (!e) { at = (at | 0x1fffff) + 1; continue; } // nothing in these 2 MB
    if (*e & 2) { u *q = (u *)((*e & -4096ul) + 0xffff888000000000ul); *q = (u)lazy_spare; lazy_spare = q; lazy_spares++; lazy_live--; }
    if (*e) { *e = 0; __asm__ volatile("invlpg (%0)" :: "r"(at) : "memory"); lazy_changed(); } at += 4096;
  }
}
// The last page is gone, in the middle of a call or of a trap. What was given back within the kernel still holds pages: whole ones of the free stretches, and those of long blocks behind their
// first page, where the row they wait in is written. No list is changed for the blocks, so it does not matter who was just walking one.
NOSSE static int salvage(void) {
  u had = lazy_spares; for (int i = 0; i < 64 && runs; i++) { struct run *r = runs; u n = r->n; u *q = (u *)((b *)r + n - 4096); if (n == 4096) runs = r->next; else r->n = n - 4096; *q = (u)lazy_spare; lazy_spare = q; lazy_spares++; }
  for (u r = 0; r < 256 && lazy_spares - had < 1024; r++) for (u *p = spare[r]; p; p = (u *)p[2]) if ((u)p >= LAZY && (u)p < LAZY_END && row_size(r) > 8192) lazy_drop(((u)p & -4096ul) + 4096, (row_size(r) - 4096) & -4096ul);
  return lazy_spares != had; }
void *kern_pages(u);
// Stretches of addresses that were given back, by size; a stretch is as long as a power of two.
static struct { u n, *at; } gaps[48]; void *mmap(void *, u, int, int, int, long); int munmap(void *, u); static void *some_pages(u);
static void *far(u n) {
  u k = 64 - __builtin_clzl(n - 1); if (gaps[k].n) { u at = gaps[k].at[--gaps[k].n]; return (void *)at; }
  if ((1ul << k) > LAZY_END - lazy_next) { last_words(); kern_said("no addresses left for the kernel's tables\n"); __builtin_trap(); }
  u at = lazy_next; lazy_next += 1ul << k; return (void *)at;
}
static void far_away(u at, u n) {
  static u most[48]; u k = 64 - __builtin_clzl(n - 1);
  if (gaps[k].n == most[k]) { if (most[k] >= 4096) return; u *t = mmap(0, most[k] ? most[k] * 16 : 4096, 3, 0, -1, 0); if (most[k]) { memcpy(t, gaps[k].at, most[k] * 8); munmap(gaps[k].at, most[k] * 8); } gaps[k].at = t; most[k] = most[k] ? most[k] * 2 : 512; }
  gaps[k].at[gaps[k].n++] = at;
}
void *mmap(void *h, u n, int p, int f, int fd, long off) {
  locked(); n = (n + 4095) & -4096ul;
  if (n > 1 << 19) return far(n);
 void *q = some_pages(n); return q ? q : far(n);
}
// whole pages in one piece, which a device may read and write
static void *some_pages(u n) {
  n = (n + 4095) & -4096ul; struct run **w = &runs, *r; void *q;
  while ((r = *w) && r->n < n) w = &r->next;
  if (!r) { if (!(q = n == 4096 ? page() : try(n, 4096))) return 0; } else if (r->n == n) { *w = r->next; q = r; } else { r->n -= n; q = (b *)r + r->n; }
  return memset(q, 0, n);
}
void *kern_pages_if(u n) { locked(); return some_pages(n); } // 0 when there is no such piece
void *kern_pages(u n) { locked(); void *q = some_pages(n); if (!q) take(n, 4096); return q; }
int munmap(void *p, u n) {
  locked(); n = (n + 4095) & -4096ul; struct run *r = p, *before = 0, *after = runs; if (!n) return 0; if ((u)p >= LAZY && (u)p < LAZY_END) { lazy_drop((u)p, n); far_away((u)p, n); return 0; }
  while (after && after < r) { before = after; after = after->next; }
  r->n = n; r->next = after;
  if (after && (b *)r + n == (b *)after) { r->n += after->n; r->next = after->next; }
  if (before && (b *)before + before->n == (b *)r) { before->n += r->n; before->next = r->next; } else if (before) before->next = r; else runs = r;
  return 0;
}
// ---- pages that go to and fro between us and the programs (room.blood)
static u gap(void) { u n = 0; for (u i = 0; i < mem.n; i++) n += mem.s[i].hi - mem.s[i].lo; return (n + mem.small.hi - mem.small.lo) / 4096; }
u kern_pages_left(void) { return lazy_spares + gap(); }
u kern_loose(void) { u n = loose; for (struct run *r = runs; r; r = r->next) n += r->n; return n / 4096; }
u kern_spares(void) { return lazy_spares; }
static u little; void kern_least(u n) { little = n; }
int kern_short(void) { return lazy_spares < little && lazy_spares + gap() < little; }
void kern_page_in(u p) { locked(); *(u *)p = (u)lazy_spare; lazy_spare = (u *)p; lazy_spares++; }
u kern_page_out(void) { locked(); u *q = lazy_spare; if (!q) return 0; lazy_spare = (u *)*q; lazy_spares--; return (u)q - 0xffff888000000000ul; }
// What was given back is put together again: whole pages of it can go to anybody, what is left at the ends of a stretch becomes smaller blocks.
static struct bit *by_address(struct bit *l) {
  for (u w = 1;; w *= 2) { struct bit *p = l, *tail = 0; u merges = 0; l = 0;
    while (p) { merges++; struct bit *q = p; u a = 0, b = w; for (; a < w && q; a++) q = q->next;
      while (a || (b && q)) { struct bit *e; if (!a || (b && q && q < p)) { e = q; q = q->next; b--; } else { e = p; p = p->next; a--; } if (tail) tail->next = e; else l = e; tail = e; }
      p = q; }
    if (tail) tail->next = 0; if (merges <= 1) return l; }
}
static void scraps(u a, u n) { while (n >= 80) { u r = row(n); while (r && row_size(r) > n) r--; u s = row_size(r); if (s > n || r > 32) break; u *q = (u *)a; q[0] = r; q[1] = 0; q[2] = (u)spare[r]; spare[r] = q; loose += s; a += s; n -= s; } crumb(a, n); }
void kern_squeeze(void) {
  struct bit *l = crumbs; u end = 0, at = 0; crumbs = 0;
  for (u r = 0; r < 256; r++) for (u *p = spare[r], *next; p; p = next) { next = (u *)p[2]; if ((u)p >= LAZY && (u)p < LAZY_END) { lazy_drop((u)p, row_size(r)); far_away((u)p, row_size(r)); } else { struct bit *x = (void *)p; x->n = row_size(r); x->next = l; l = x; } }
  __builtin_memset(spare, 0, sizeof spare); loose = 0;
  for (struct run *r = runs, *next; r; r = next) { next = r->next; struct bit *x = (void *)r; u n = r->n; x->n = n; x->next = l; l = x; } runs = 0;
  for (struct bit *x = by_address(l), *next; at || x; x = next) {
    next = 0; if (x) { next = x->next; if (at && (u)x == end) { end += x->n; continue; } }
    if (at) { u a = (at + 4095) & -4096ul, b = end & -4096ul; if (a < b) { for (u q = b; q > a; q -= 4096) kern_page_in(q - 4096); scraps(at, a - at); scraps(b, end - b); } else scraps(at, end - at); }
    if (x) { at = (u)x; end = at + x->n; } else break;
  }
}
int mprotect(void *p, u n, int x) { return 0; }
int madvise(void *p, u n, int x) { if (x == 4 && (u)p >= LAZY && (u)p < LAZY_END) lazy_drop((u)p, n); else if (x == 4) memset(p, 0, n); return 0; }
extern void k_out(unsigned, unsigned); extern unsigned k_in(unsigned); extern void k_halt(void);
// built with -DEXITS: who goes out to the host, and how often. Said at the end.
#ifdef EXITS
static struct went { const char *k; u at[3], n; } went[400]; static int n_went, quiet_;
void kern_exits(const char *k) { if (quiet_) return; u sp, at[3] = {0}; __asm__("mov %%rsp, %0" : "=r"(sp)); for (int j = 0, i = 0; i < 300 && j < 3; i++) { u v = ((u *)sp)[i]; if (v >= 0xffffffff81000000ul && v < (u)kern_exits + 0x400000 && *(b *)(v - 5) == 0xe8) at[j++] = v; }
  for (int i = 0; i < n_went; i++) if (went[i].k == k && went[i].at[0] == at[0] && went[i].at[1] == at[1] && went[i].at[2] == at[2]) { __atomic_add_fetch(&went[i].n, 1, 5); return; } int i = __atomic_fetch_add(&n_went, 1, 5); if (i < 400) went[i] = (struct went){k, {at[0], at[1], at[2]}, 1}; else n_went = 400; }
#define EXIT(k) kern_exits(k)
#else
#define EXIT(k)
#endif
extern u k_ticks(void), k_rdmsr(unsigned); extern unsigned k_wrmsr(unsigned, u); extern void k_sleep(void), k_cpuid(unsigned, unsigned *);
static int aside; // our own words go to the debug port, not among the program's
int kern_loud; // but what the machine ends with goes to the console as well: Firecracker shows nobody what comes at that port
u pthread_self(void);
// Before the last words: whoever comes first says all of them, every other processor that falls keeps still, or it would end the machine in the middle of a line.
static void last_words(void) { static u who; u me = pthread_self(), none = 0; if (!__atomic_compare_exchange_n(&who, &none, me, 0, 5, 5) && none != me) for (;;) __asm__ volatile("cli; hlt"); __atomic_store_n(&kern_loud, 1, 5); }
static void wake(u k);
static int no_line; extern int con_start(const char *), rng_start(const char *, b *); extern int con_write(const b *, u), con_more(void); extern b con_take(void); // no_line: there is no serial chip
long write(int fd, const void *p, u n) { const b *s = p; if (fd >= 1 << 20) { wake(fd - (1 << 20)); return n; } if (fd == 3 && aside) { for (u i = 0; i < n; i++) k_out(0xe9, s[i]); if (!kern_loud) return n; } if (no_line) { con_write(p, n); return n; } for (u i = 0; i < n; i++) { EXIT("letter"); for (u k = 0; !(k_in(0x3fd) & 0x20) && !(kern_loud && k > 1000000); k++); k_out(0x3f8, s[i]); } return n; }
void kern_said(const char *s) { write(3, "kern: ", 6); write(3, s, strlen(s)); }
static void show(const char *f, __builtin_va_list a) { for (; *f; f++) { if (*f != '%') { write(3, f, 1); continue; } while (f[1] == 'l' || f[1] == 'z') f++; f++; char t[24]; int k = 24;
    if (*f == '.' && f[1] == '*' && f[2] == 's') { f += 2; int n = __builtin_va_arg(a, int); const char *x = __builtin_va_arg(a, const char *); if (x && n > 0) write(3, x, n); }
    else if (*f == 's') { const char *x = __builtin_va_arg(a, const char *); if (x) write(3, x, strlen(x)); } else if (*f == 'd' || *f == 'u') { u v = __builtin_va_arg(a, u); if (f[-1] == '%') v = (unsigned)v; do t[--k] = 48 + v % 10; while (v /= 10); write(3, t + k, 24 - k); } else write(3, f, 1); } }
int dprintf(int fd, const char *f, ...) { __builtin_va_list a; __builtin_va_start(a, f); show(f, a); __builtin_va_end(a); return 0; }
int printf(const char *f, ...) { __builtin_va_list a; __builtin_va_start(a, f); show(f, a); __builtin_va_end(a); return 0; }
#ifdef LOCKS
#define LOCKS_SAID locks_said();
#else
#define LOCKS_SAID
#endif
static void exits_said(void) {
#ifdef EXITS
  quiet_ = 1; for (int i = 0; i < n_went; i++) dprintf(3, "exit %s %u %u %u %u\n", went[i].k, (unsigned)went[i].n, (unsigned)went[i].at[0], (unsigned)went[i].at[1], (unsigned)went[i].at[2]);
#endif
}
#ifdef LOCKS
static void locks_said(void);
#endif
static void power_off(void);
void _exit(int c) { exits_said(); LOCKS_SAID if (aside) { char t[16] = "kern-exit "; int k = 10; c &= 255; if (c > 99) t[k++] = 48 + c / 100; if (c > 9) t[k++] = 48 + c / 10 % 10; t[k++] = 48 + c % 10; t[k++] = 10; write(3, t, k); } k_out(0x501, c); power_off(); k_halt(); for (;;); }
void exit(int c) { _exit(c); }
void kern_no_room(void) { last_words(); kern_said("Out of memory: a single call used all that is kept for it, and nothing can be freed\n"); full(4096); _exit(97); }
void hv_stop(const char *s) { last_words(); kern_said(s); _exit(97); }
void abort(void) { _exit(134); }
static int err; int *__errno_location(void) { err = 38; return &err; }
char **environ;
static int no(void) { err = 38; return -1; }
#define NO(f) int f() { return no(); }
NO(fcntl) NO(sigaction) NO(sigaltstack) NO(getpid) NO(isatty) NO(sched_yield) NO(lseek) NO(pthread_create) NO(pthread_join) NO(pthread_detach) NO(nanosleep) NO(kill) NO(raise) NO(sigemptyset) NO(sigprocmask) NO(pthread_sigmask) NO(putchar) NO(puts) NO(clock_gettime) NO(dl_iterate_phdr) NO(unlink) NO(rename)
long syscall(long n, ...) { return no(); }
u getauxval(u k) { return 0; }
u pthread_self(void) { u c; __asm__("mov %%gs:0, %0" : "=r"(c)); return c; }
char *getenv(const char *k) { return 0; }
int atexit(void (*f)(void)) { return 0; }
NO(uname) NO(sysconf) NO(sched_getaffinity) NO(pthread_getcpuclockid) NO(pthread_attr_setstacksize) NO(pthread_attr_setguardsize) NO(pthread_attr_init) NO(pthread_attr_destroy) NO(eventfd) NO(epoll_ctl) // the lock of the library names them for when it has to wait, which never happens under ours
NO(pthread_key_create) NO(pthread_setspecific) NO(pthread_atfork) NO(getppid)
int getpagesize(void) { return 4096; }
void *memchr(const void *p, int c, u n) { const b *x = p; for (; n--; x++) if (*x == (b)c) return (void *)x; return 0; }
void *dlsym(void *h, const char *n) { return 0; }
char *dlerror(void) { return "none"; }

typedef unsigned U; typedef unsigned short H; typedef unsigned __int128 W;
#define PHYS 0xffff888000000000ul
static void hexed(const char *w, u v) { char t[40]; int k = 0; while (*w) t[k++] = *w++; for (int i = 60; i >= 0; i -= 4) t[k++] = "0123456789abcdef"[v >> i & 15]; t[k++] = ' '; write(3, t, k); }
static void full(u n) { // what was asked, and what lies unused
  hexed("asked ", n); hexed("of ", heap_size); u all = 0; for (int r = 0; r < 256; r++) { u k = 0; for (u *p = spare[r]; p; p = (u *)p[2]) k += row_size(r); all += k; } hexed("given back ", all); all = 0; for (struct run *r = runs; r; r = r->next) all += r->n; hexed("free pages ", all);
  u sp; __asm__("mov %%rsp, %0" : "=r"(sp)); write(3, "\n", 1); for (int k = 0, i = 0; i < 4000 && k < 24; i++) { u v = ((u *)sp)[i]; if (v >= 0xffffffff81000000ul && v < (u)take + 0x400000 && *(b *)(v - 5) == 0xe8) { hexed("", v); k++; } } write(3, "\n", 1); }
__attribute__((force_align_arg_pointer)) void kern_broke(u n, u code, u pc, u at, u sp) { static int twice; last_words(); if (twice++) _exit(97); kern_said("the kernel itself broke: "); hexed("trap ", n); hexed("code ", code); hexed("pc ", pc); hexed("address ", at); hexed("sp ", sp); write(3, "\n", 1); _exit(97); }

// A trap in Blood (a number too big, an index past the end, a broken promise). In a function that C or Blood calls by its C name (all of the network, and kern_cpu, where every
// processor runs) the runtime would write a text nobody reads, let go of the locks, and have the call answer 0 with its work half done. Its first step on that road is snprintf, which
// nobody else calls, and its last is longjmp: both end here, while the locks are still held, so no other processor sees what is half done. The symbols in out/bloodykernel.sym turn the addresses into names.
extern b end_[]; static void tripped(const char *f, __builtin_va_list *a) {
  static int twice; last_words(); if (twice++) _exit(97); // one message, whole
  kern_said("the kernel tripped over itself: "); if (a) show(f, *a); else write(3, f, strlen(f)); write(3, "\nkern: called from ", 19);
  u sp; __asm__("mov %%rsp, %0" : "=r"(sp)); for (int k = 0, i = 0; i < 4000 && k < 32; i++) { u v = ((u *)sp)[i]; if (v >= 0xffffffff81000000ul && v < (u)end_ && *(b *)(v - 5) == 0xe8) { hexed("", v); k++; } } write(3, "\n", 1); _exit(97); }
int snprintf(char *o, u n, const char *f, ...) { __builtin_va_list a; __builtin_va_start(a, f); tripped(f, &a); return 0; }
void kern_jumped(void) { tripped("a jump out of a call", 0); }

// ---- several processors. The rules are at the top of src/smp.blood; the first instructions of each are in boot.S, which also knows the first words of this
#define MAX 32
struct cpu { u self, sp, frame, fs, user_sp; volatile u root; u trap_top, top_at; volatile u *top; u pad[7]; volatile u asked, coming; u pad2[6]; volatile u done, look; u id, lapic, holds, odd; U pkru, pad3; u tss, lazy; volatile u kern; volatile U eoi, pad5; u pad4[5]; u gdt[10]; struct { H n; u at; } __attribute__((packed)) gdtr; volatile U alive, warped; };
extern b cpus[][4096]; extern b ap_code[], ap_end[], ap_who[], tls_end[], tls_first[], tls_given[], tls_size[]; extern u pml4[], pdpt[], gdt[]; extern void k_wrfs(void *), k_enter_as(void *, U);
NOSSE static inline struct cpu *CPU(U k) { return (struct cpu *)(void *)cpus[k]; }
#define TOP(p) ((u)(p) >= 0xffffffff80000000ul ? (u)(p) - 0xffffffff80000000ul : (u)(p) - PHYS)
_Static_assert(__builtin_offsetof(struct cpu, top) == 64 && __builtin_offsetof(struct cpu, asked) == 128 && __builtin_offsetof(struct cpu, coming) == 136 && __builtin_offsetof(struct cpu, done) == 192 && __builtin_offsetof(struct cpu, look) == 200 && __builtin_offsetof(struct cpu, odd) == 232 && __builtin_offsetof(struct cpu, pkru) == 240 && __builtin_offsetof(struct cpu, tss) == 248 && __builtin_offsetof(struct cpu, kern) == 264 && __builtin_offsetof(struct cpu, eoi) == 272 && __builtin_offsetof(struct cpu, gdt) == 320, "boot.S counts on it");
// -DBROKEN=N leaves out one thing the kernel must do, to see whether the tests notice. 0: nothing is left out.
#ifndef BROKEN
#define BROKEN 0
#endif
int many; static U n_cpus = 1, has_aux; static volatile U gate __attribute__((aligned(64))); static struct { U pad[16]; } gate_pad_ __attribute__((aligned(64), used)); static volatile u crew; static volatile U parked;
NOSSE static inline struct cpu *me(void) { struct cpu *c; __asm__ volatile("mov %%gs:0, %0" : "=r"(c)); return c; }
static inline void pause_(void) { __asm__ volatile("pause"); }
static inline void again(void) { u x; __asm__ volatile("mov %%cr3, %0; mov %0, %%cr3" : "=r"(x) :: "memory"); }
// The same with the kernel's own pages, which are global: a changed CR4.PGE drops all there is, of every program too.
static void everything(void) { u x; __asm__ volatile("mov %%cr4, %0; xor $0x80, %0; mov %0, %%cr4; xor $0x80, %0; mov %0, %%cr4" : "=r"(x) :: "memory", "cc"); }
static volatile U *apic(U r) { return (volatile U *)(PHYS + 0xfee00000 + r); }
// Below a hypervisor every touch of that page is a page fault of the host's, which then has to read our instruction to see what we wanted. So where the processor offers it, the same
// registers are reached as numbered ones (x2APIC), as Linux does as a guest: one write sends an interrupt, and there is no delivery bit to wait for. Off with `x2apic=off`.
int x2apic;
static U ar(U r) { return x2apic ? (U)k_rdmsr(0x800 + (r >> 4)) : *apic(r); }
static void aw(U r, U v) { if (x2apic) k_wrmsr(0x800 + (r >> 4), v); else *apic(r) = v; }
static void send(U to, U what) { EXIT("send"); if (x2apic) { __asm__ volatile("mfence; lfence" ::: "memory"); k_wrmsr(0x830, (u)to << 32 | what); return; } // such a write does not wait for the ones before it, so they are waited for
  while (*apic(0x300) & 0x1000) pause_(); *apic(0x310) = to << 24; *apic(0x300) = what; } // interrupts are off, so the two words stay together
#define V_FORGET 34
#define V_LOOK 35
#define V_WAKE 36
static void tell_cpu(struct cpu *c, U v) { send(c->lapic, 0x4000 | v); }
// An interrupt for another processor, and setting our own timer, are ways out to the host, a microsecond or more each, and whoever is woken stands at the gate next. So whoever holds the
// gate only writes down what it owes, and does it right after opening (pay). `sends=held`, `arm=held`: at once, as before. Not for interrupts somebody waits for with the gate shut.
static struct { U wakes, looks; u arm; u pad[6]; } owed[64] __attribute__((aligned(64))); static int sends_held, arm_held;
static int owe(u k, int look) { struct cpu *c = me(); if (sends_held || !c->holds || k >= 32) return 0; if (look) owed[c->id].looks |= 1u << k; else owed[c->id].wakes |= 1u << k; return 1; }
static void arm_now(u ns);
static void pay(u id) { if (owed[id].arm) { u ns = owed[id].arm; owed[id].arm = 0; arm_now(ns); }
  U w = owed[id].wakes, l = owed[id].looks; if (!(w | l)) return; owed[id].wakes = owed[id].looks = 0;
  for (; w; w &= w - 1) tell_cpu(CPU(__builtin_ctz(w)), V_WAKE); for (; l; l &= l - 1) tell_cpu(CPU(__builtin_ctz(l)), V_LOOK); }
static int pass_on(void); static u news(H); static void wake(u k) { if (BROKEN == 6) return; if (k < n_cpus && !owe(k, 0)) tell_cpu(CPU(k), V_WAKE); }
// A large reservation of the kernel's own is only used under the lock. Whoever changes a page of it that was there counts that, and each processor
// that takes the lock and sees another count than last time forgets everything first. What was not there nobody remembers.
NOSSE static void lazy_row(u row, u e) { for (U k = 0; k < MAX; k++) { u *t = (u *)CPU(k)->top; if (t) t[row] = e; } }
NOSSE static int may_lazy(void) { return !many || me()->holds; }
NOSSE static void lazy_changed(void) { __atomic_store_n(&lazy_turn, lazy_turn + 1, 5); me()->lazy = lazy_turn; }
static int lazy_behind(void) { return BROKEN != 23 && me()->lazy != __atomic_load_n(&lazy_turn, 5); }
static void locked(void) { if (many && !me()->holds) { kern_said("the kernel's memory was used without the lock\n"); __builtin_trap(); } }
// What a processor remembers of a program may stay when another one runs, under one of 16 numbers (PCID 1 to 16; 0 is the kernel alone). Nobody is asked about
// tables he does not have loaded. Instead everything that is forgotten counts, for its program (tlb_gen, by the program's number) or for all (tlb_all), before
// anybody is asked; who loads tables again and finds another count than when he last did forgets them first. Both only grow, so an equal sum means neither moved.
#define KEEPS 16
static int pcids; static volatile u tlb_gen[4096], tlb_all; static struct { u root, gen; } keeps[MAX][KEEPS]; static U keep_at[MAX], keep_next[MAX];
static inline U asid_of(u root) { return root >> 48 & 4095; }
void k_root(u root) {
  struct cpu *c = me(); U id = c->id, i; u at = root & 0xfffffffff000ul;
  __atomic_exchange_n(&c->root, -1ul, 5); // who changes something from here on asks us, whatever we load; what was changed before is in the count that we read next. `ask` has the other half
  if (!pcids) { __asm__ volatile("mov %0, %%cr3" :: "r"(at) : "memory"); __atomic_store_n(&c->root, root, __ATOMIC_RELEASE); return; }
  u gen = tlb_gen[asid_of(root)] + tlb_all, keep = 0; __atomic_thread_fence(5);
  for (i = 0; i < KEEPS && keeps[id][i].root != root; i++);
  if (i == KEEPS) { i = keep_next[id]; keep_next[id] = (i + 1) % KEEPS; keeps[id][i].root = root; } else if (keeps[id][i].gen == gen || BROKEN == 21) keep = 1ul << 63;
  keeps[id][i].gen = gen; keep_at[id] = i;
  __asm__ volatile("mov %0, %%cr3" :: "r"(at | (i + 1) | keep) : "memory"); __atomic_store_n(&c->root, root, __ATOMIC_RELEASE);
}
// Once the first four GB are no longer mapped address for address, or a program would see them there.
// Whether the command line has this word before `--`.
int said_word(const char *line, const char *word) { u n = strlen(word); for (const char *w = line; *w; w++) { if (!memcmp(w, "-- ", 3)) break; if ((w == line || w[-1] == ' ') && !memcmp(w, word, n) && (!w[n] || w[n] == ' ')) return 1; } return 0; }
// The number behind a word like `looks=` before `--`, in millionths of a second; `old` when it is not there.
static u said_us(const char *line, const char *word, u old) { u n = strlen(word), v = 0; for (const char *w = line; *w; w++) { if (!memcmp(w, "-- ", 3)) break; if ((w == line || w[-1] == ' ') && !memcmp(w, word, n) && w[n] >= '0' && w[n] <= '9') { for (w += n; *w >= '0' && *w <= '9' && v < 10000000; w++) v = v * 10 + (*w - '0'); return v * 1000; } } return old; }
// Numbers for programs (PCID) only with the word `pcid=on`, until a real processor has tried them: the emulator has none.
static void tlb_start(void) { u x; __asm__ volatile("mov %%cr4, %0" : "=r"(x)); __asm__ volatile("mov %0, %%cr4" :: "r"(x | 0x80) : "memory"); }
static void pcid_start(const char *line) { U r[4]; k_cpuid(1, r); u x; if (!(r[2] >> 17 & 1) || !said_word(line, "pcid=on")) return; __asm__ volatile("mov %%cr4, %0" : "=r"(x)); __asm__ volatile("mov %0, %%cr4" :: "r"(x | 1 << 17) : "memory"); pcids = 1; kern_said("pcid: programs keep what the processor remembers of them\n"); }
// Leaves the program's tables. What is remembered under their number counts again only if nothing of theirs is forgotten until then. Only once that is so may others see it.
static void leave(struct cpu *c) { if (!c->root) return; __asm__ volatile("mov %0, %%cr3" :: "r"(c->top_at) : "memory"); __atomic_store_n(&c->root, 0, __ATOMIC_RELEASE); }
// What others asked of us, done while we are in the kernel, which never uses a program's addresses. Whoever waits for anything calls this all the time, or two processors would wait for each other.
static inline void answer(void) { struct cpu *c = me(); u n = __atomic_load_n(&c->asked, __ATOMIC_ACQUIRE); if (n != c->done) { if (BROKEN != 4) leave(c); __atomic_store_n(&c->done, n, __ATOMIC_RELEASE); } }
static u since(void);
// Another processor owes us an answer and has not given it. The host may simply not run it: a paused machine, one that was saved, a full server. So it is asked again every second, should the
// question have been lost, after ten that is said once, and the wait goes on, as in Linux. Time alone never ends the kernel. `n` counts the seconds; true: ask again.
static int asks_again(u from, U *n, const char *what) {
  if (since() - from < (*n + 1) * 1000000000ul) return 0;
#if BROKEN == 12
  if (*n >= 60) { kern_said(what); __builtin_trap(); }
#endif
  if (++*n == 10) { int was = kern_loud; kern_loud = 1; kern_said(what); kern_loud = was; } return BROKEN != 13; }
static U deaf; // for a test, `deaf=SECONDS`: the second processor hears nothing for that long, once
static void deaf_now(void) { if (__builtin_expect(deaf == 0, 1) || me()->id != 1 || since() < 5000000000ul || !me()->root) return; u e = since() + deaf * 1000000000ul; deaf = 0; kern_said("the second processor is deaf now\n"); while (since() < e) pause_(); kern_said("it hears again\n"); }
// Every other processor that has the tables `root` loaded (0: any) forgets, before this returns.
// A processor the host has taken away can neither answer nor use what it remembers. KVM says so in a page of ours, and if we leave it a note there, forgets everything for
// it before it runs again: then nobody has to wait for it with the gate shut. Only for changed entries. Tables that are given back must be out of its hands first (nobody_has).
static struct { u steal; U ver, fl; volatile b gone, pad[43]; } __attribute__((aligned(64))) stolen[MAX]; static int tells;
static int eois; // `pveoi=on`: KVM says in a word of ours when it need not hear that we took an interrupt (quiet in boot.S), as Linux has it. Only with the word until KVM has run it
static int alone_; // `poll=ours`: after a HLT KVM itself looks for up to 0.2 ms whether we are wanted again, in the host's time. We have looked before the HLT already (rest), so it is told not to
static void tells_start(struct cpu *c) { if (alone_) k_wrmsr(0x4b564d05, 0); if (eois) k_wrmsr(0x4b564d04, ((u)&c->eoi - 0xffffffff80000000ul) | 1); if (tells) k_wrmsr(0x4b564d03, ((u)&stolen[c->id] - 0xffffffff80000000ul) | 1); }
static void tells_look(const char *line) {
  if (said_word(line, "poll=ours")) { U e[4]; k_cpuid(0x40000000, e); if (e[1] == 0x4b4d564b) { k_cpuid(0x40000001, e); alone_ = e[0] >> 12 & 1; } kern_said(alone_ ? "the host does not look after a HLT\n" : "the host cannot be told how to wait\n"); }
  if (said_word(line, "pveoi=on")) { U e[4]; k_cpuid(0x40000000, e); if (e[1] == 0x4b4d564b) { k_cpuid(0x40000001, e); eois = e[0] >> 6 & 1; } }
  // only with the word `pvflush` on the command line, until it has been through a test under KVM
  if (!said_word(line, "pvflush")) return;
  U c[4]; k_cpuid(0x40000000, c); if (BROKEN == 11 || c[1] != 0x4b4d564b) return; k_cpuid(0x40000001, c); tells = (c[0] >> 5 & 1) && (c[0] >> 9 & 1); } // steal time, and forgetting on request
static int host_forgets(U k) { if (!tells) return 0; b v = __atomic_load_n(&stolen[k].gone, __ATOMIC_ACQUIRE); return (v & 1) && __atomic_compare_exchange_n(&stolen[k].gone, &v, v | 2, 0, 5, 5); }
#ifdef LOCKS
static void forget_timed(int on); static u spared;
#define SPARED spared++;
#else
#define SPARED
#endif
// A processor that is in the kernel uses no address of a program's. It need not be interrupted, and nobody has to wait for it: `kern` says so, and on its way into the program it takes that
// back, then looks whether anybody has asked, and forgets first (hv_vcpu_run in boot.S; we count first and look then, so one of the two sees the other). Only for tables that are given
// back it is waited for, because a processor also goes through tables by guessing; whoever waits in the kernel answers, and who sleeps has left them. Off with `late=off`.
static int late = 1; static volatile u asks_n, sent_n, spared_n, once_n;
// An interrupt that is on its way and not yet taken covers whatever is asked until then: who takes it says so first and reads the count after (for_others and own_trap in boot.S), we count first and look then. Off with `once=off`.
static int once = 1;
// One interrupt for all of them where one write can say so: up to 16 in a group with x2APIC, or everybody but us.
static void tell_these(U *who, U n) {
  __atomic_fetch_add(&asks_n, 1, 0); if (!n) return; __atomic_fetch_add(&sent_n, n, 0);
  if (late && n > 1 && !x2apic && n == n_cpus - 1) { send(0, 0xc4000 | V_FORGET); return; }
  if (!late || n == 1 || !x2apic) { for (U i = 0; i < n; i++) tell_cpu(CPU(who[i]), V_FORGET); return; }
  for (U i = 0; i < n; i++) { U g = CPU(who[i])->lapic >> 4, bits = 0, first = 1; for (U k = 0; k < n; k++) { U l = CPU(who[k])->lapic; if (l >> 4 != g) continue; if (k < i) { first = 0; break; } bits |= 1u << (l & 15); } if (first) send(g << 16 | bits, 0x4800 | V_FORGET); }
}
static void ask(u asid, int all, int given_back) {
  if (BROKEN == 1) return;
  struct cpu *m = me(); u want[MAX]; U n = 0, who[MAX], out[MAX], n_out = 0;
  __atomic_thread_fence(5); // the changed entries are out before we look who has them loaded; boot.S has the other half
  for (U k = 0; k < n_cpus; k++) { struct cpu *c = CPU(k); if (c == m) continue; u r = c->root; if (!r || (r != -1ul && !all && r >> 48 != asid)) continue;
    if (!given_back && host_forgets(k)) { SPARED continue; }
    u w = __atomic_add_fetch(&c->asked, 1, 5); if (late && __atomic_load_n(&c->kern, 5)) { __atomic_fetch_add(&spared_n, 1, 0); if (!given_back) continue; } else if (__atomic_exchange_n(&c->coming, 1, 5) && once) __atomic_fetch_add(&once_n, 1, 0); else out[n_out++] = k;
    want[n] = w; who[n++] = k; }
  tell_these(out, n_out);
  if (BROKEN == 2) return;
  u from = since(); U slow = 0;
#ifdef LOCKS
  forget_timed(1);
#endif
  for (U i = 0; i < n; i++) while (__atomic_load_n(&CPU(who[i])->done, __ATOMIC_ACQUIRE) < want[i]) { if (late && (given_back ? !CPU(who[i])->root : __atomic_load_n(&CPU(who[i])->kern, 5))) break; answer(); pause_(); if (asks_again(from, &slow, "a processor has not answered for 10 seconds; waiting on\n")) tell_cpu(CPU(who[i]), V_FORGET); }
#ifdef LOCKS
  if (n) forget_timed(0);
#endif
}
// Other seats' changes to our program's space that were made before our turn, but that not every processor has forgotten yet: our program goes on only after that, since it may know of them.
static void others_told(void) { struct cpu *m = me(); for (U k = 0; k < n_cpus; k++) { struct cpu *c = CPU(k); if (c == m || !c->frame) continue; volatile u *p = (volatile u *)(c->frame + 0x138); u v = *p; while (v && *p == v) { answer(); pause_(); } } }
// Whether any other seat still has to have something forgotten that it changed in an earlier turn.
static u others_owe(void) { struct cpu *m = me(); __atomic_thread_fence(5); for (U k = 0; k < n_cpus; k++) { struct cpu *c = CPU(k); if (c != m && c->frame && *(volatile u *)(c->frame + 0x138)) return 1; } return 0; }
// On the way into the program, or from forget_now: what the frame's words say is to be forgotten, by us first and then by all others.
static volatile u fulls_n, fews_n; // how often the program that goes on lost all it had, or only some pages
static volatile u alls_n; // how often everybody had to forget everything
void k_tell(b *f) {
  u what = *(u *)(f + 0x148), v = *(u *)(f + 0x140); struct cpu *c = me(); if (what & 4) __atomic_fetch_add(&alls_n, 1, 0);
  if (!(what & 14)) goto others;
  U a = v >> 48 & 4095; int mine = c->root && c->root == *(u *)(f + 0x150) && (what & 4 || asid_of(c->root) == a);
  if (c->root && c->root != *(u *)(f + 0x150)) leave(c);
  if (mine) { if (what & 12) { __atomic_fetch_add(&fulls_n, 1, 0); again(); } else { __atomic_fetch_add(&fews_n, 1, 0); for (u p = v & 0xfffffffff, z = p + (v >> 36 & 0xfff); p <= z; p++) __asm__ volatile("invlpg (%0)" :: "r"(p << 12) : "memory"); } } // bits 36 to 47: how many pages follow the first (forget_what)
  if (pcids) { // first forgotten, then counted: what others counted in between is still to be done here
    u was = what & 4 ? tlb_gen[asid_of(c->root)] + __atomic_fetch_add(&tlb_all, 1, 5) : __atomic_fetch_add(&tlb_gen[a], 1, 5) + tlb_all;
    if (mine && keeps[c->id][keep_at[c->id]].gen == was) keeps[c->id][keep_at[c->id]].gen = was + 1; }
  if (many) ask(v >> 48, (what & 4) != 0, (what & 32) != 0); // 32: tables are among it
others:
  *(u *)(f + 0x148) = what & ~110ul; __atomic_store_n((u *)(f + 0x138), 0, __ATOMIC_RELEASE); // ours first, or two would wait for each other
  if (what & 64) others_told();
}
// The program with this number runs on no other processor, and something of it changed: who still has its tables loaded is in the kernel and forgets on its way out, who kept something of it
// under its number finds another count. So nobody is interrupted, and what else this turn has to have forgotten stays small.
static volatile u asides_n;
static void aside_(u a) { struct cpu *c = me(); __atomic_fetch_add(&asides_n, 1, 0); __atomic_fetch_add(&tlb_gen[a & 4095], 1, 5); if (c->root && c->root != -1ul && c->root >> 48 == a) leave(c); if (many) ask(a, 0, 0); }
// The tables `root` are about to be given back: nobody may have them loaded, not even to guess.
static void nobody_has(u root) { if (BROKEN == 7) return; struct cpu *c = me(); __atomic_fetch_add(&tlb_gen[asid_of(root)], 1, 5); if (c->root == root) leave(c); if (many) ask(root >> 48, 0, 1); }
// Who waits at the gate looks for a short while, about what going to sleep and being woken costs, and then sleeps. On a host with more virtual processors than
// real ones the holder may not be running at all, and everybody who only looks keeps a real one from it. Whoever opens the gate gets one sleeper up; that one
// takes its name off the list only if it was not taken off for it, so an open gate with a name on the list always has somebody on the way.
// A turn is held for up to 80 us, and below another machine a sleep and the interrupt that ends it cost more than that: whoever slept after 20 us came late to every gate,
// which then stood open for it alone. Linux as a guest looks for about as long as this too. `looks=20` on the command line (us) is how it was.
#ifndef LOOKS
#define LOOKS 500000 // nanoseconds
#endif
static u looks = LOOKS;
#ifdef LOCKS
// Who holds the gate, for how long and on what; who waits. Changed only by the holder, but for the waiter's own row.
struct lk { u n, busy, wait, wmost, w2, naps, held, hmost, h[5], part[4], pmost[4], pn[4], hm_part[4], now[4], t0, nr, hm_nr; }; static struct lk lk;
static u since(void);
static inline void part(int k, u from) { u d = since() - from; lk.part[k] += d; lk.now[k] += d; lk.pn[k]++; if (d > lk.pmost[k]) lk.pmost[k] = d; }
static volatile u woke_at[64], woke_n[64]; static struct { u n, sum, most, over, took, took_most; } late; // from the wake-up sent to the sleeper running, and how often the gate was taken meanwhile
static void got_in(u from, int busy, int naps) { u t = since(), w = t - from; lk.n++; if (busy) { lk.busy++; lk.wait += w; if (w > lk.wmost) lk.wmost = w; lk.w2 += w > 2000000; lk.naps += naps; } for (int i = 0; i < 4; i++) lk.now[i] = 0; lk.t0 = t; }
static void goes_out(void) { u d = since() - lk.t0; lk.held += d; lk.h[d < 50000 ? 0 : d < 1000000 ? 1 : d < 5000000 ? 2 : d < 20000000 ? 3 : 4]++; if (d > lk.hmost) { lk.hmost = d; for (int i = 0; i < 4; i++) lk.hm_part[i] = lk.now[i]; } }
static void lk_num(const char *w, u v) { char t[24]; int k = 24; do t[--k] = 48 + v % 10; while (v /= 10); write(3, w, strlen(w)); write(3, t + k, 24 - k); }
static void locks_said(void) { static const char *P[] = {" forget", " getout", " disk", " free"}; lk_num("LOCK us all ", since() / 1000); lk_num(" in ", lk.n); lk_num(" busy ", lk.busy); lk_num(" waited ", lk.wait / 1000); lk_num(" longest ", lk.wmost / 1000); lk_num(" over2ms ", lk.w2); lk_num(" naps ", lk.naps);
  lk_num(" | held ", lk.held / 1000); lk_num(" longest ", lk.hmost / 1000); lk_num(" of it forget ", lk.hm_part[0] / 1000); lk_num(" getout ", lk.hm_part[1] / 1000); lk_num(" disk ", lk.hm_part[2] / 1000); lk_num(" | <50us ", lk.h[0]); lk_num(" <1ms ", lk.h[1]); lk_num(" <5ms ", lk.h[2]); lk_num(" <20ms ", lk.h[3]); lk_num(" more ", lk.h[4]);
  for (int i = 0; i < 3; i++) { lk_num(P[i], lk.pn[i]); lk_num(" times ", lk.part[i] / 1000); lk_num(" longest ", lk.pmost[i] / 1000); } lk_num(" spared ", spared); lk_num(" | woken ", late.n); lk_num(" ran after us ", late.sum / 1000); lk_num(" longest ", late.most / 1000); lk_num(" over1ms ", late.over); lk_num(" gate taken meanwhile ", late.took); lk_num(" most ", late.took_most); write(3, "\n", 1); }
#define PART(k, x) { u f_ = since(); x; if (me()->holds) part(k, f_); }
#else
#define PART(k, x) { x; }
#endif
static volatile U waits; static u armed[]; static void tell_cpu(struct cpu *, U);
// Whoever was woken needs a moment to get here, and who has just left would be back before it, again and again: seen were 44 ms of waiting where nobody held the gate
// for one. So who has waited for long is let in first: the open gate is kept for it. Not for ever, its processor may have been taken away: then it is anybody's.
#define PATIENCE 100000 // nanoseconds: so long a wait is no accident any more
#define KEPT 100000 // nanoseconds: more than waking up takes
static volatile U saved_for; static volatile u saved_till, came[64]; // saved_for: 1 + the processor
static inline int not_ours(struct cpu *c) { U k = saved_for; return k && k != c->id + 1 && since() < saved_till; }
static U next_up(u id) { U w = waits; if (!w) return 0; U next = w & ~((2u << id) - 1); return 1 + __builtin_ctz(next ? next : w); }
static void keep_for(u id) { U k = next_up(id); if (k && BROKEN != 10 && since() - came[k - 1] > PATIENCE) { saved_till = since() + KEPT; __atomic_store_n(&saved_for, k, 5); } } // before the gate opens
#ifdef LOCKS
#define WOKEN woke_n[k - 1] = lk.n; woke_at[k - 1] = since();
#else
#define WOKEN
#endif
static void one_up(u id) { if (BROKEN == 9) return; U k = saved_for; if (!k || !(waits >> (k - 1) & 1)) k = next_up(id); if (k && __atomic_fetch_and(&waits, ~(1u << (k - 1)), 5) >> (k - 1) & 1) { WOKEN tell_cpu(CPU(k - 1), V_WAKE); } }
#ifdef LOCKS
#define NAPPED naps++; { u a = woke_at[c->id]; if (a) { u d = since() - a, g = lk.n - woke_n[c->id]; woke_at[c->id] = 0; late.n++; late.sum += d; late.over += d > 1000000; late.took += g; if (d > late.most) late.most = d; if (g > late.took_most) late.took_most = g; } }
#else
#define NAPPED
#endif
// The way in (option keep=on: the plain one, below). Who waits awake looks at a line of its own and stands in `lookers`; who has looked for long sleeps and stands in `waits`.
// - Whoever opens the gate tells ONE that looks, the next by number, so the others do not pull at the gate's line; it still has to take the gate, and whoever comes by may be faster.
//   Every 32nd round each looks at the gate itself: if the one that was told is not running (its real processor may be gone), the open gate waits a microsecond or two for the rest.
// - An open gate is never kept for anybody. Who has waited awake for HUNGRY says so, and is handed the shut gate at the next opening (Linux's mutex does so, too, after a millisecond).
// - A sleeper is got up when nobody looks, or once in HUNGRY, so that it does not sleep for ever while others keep coming; then it is one of those that look.
// No waiter is forgotten: the opener opens (or hands over), then reads `lookers` and `waits`; who goes to sleep leaves `lookers`, enters `waits`, then reads the gate. One sees the other.
// Only who holds the gate takes a bit out of another's name in `lookers`, and whoever finds its own bit gone has been handed the gate.
#define HUNGRY 1000000ul
static struct { volatile U turn; U pad[15]; } node_[64] __attribute__((aligned(64))); // 0 look on, 1 the gate was opened, 2 it is yours
static struct { volatile U lookers, hungry; volatile u upped; U pad[12]; } gate_who __attribute__((aligned(64))); static int gate_old;
static int gate_take(void) { return !gate && !__atomic_exchange_n(&gate, 1, 5); }
static int gate_leave(U bit) { return __atomic_fetch_and(&gate_who.lookers, ~bit, 5) & bit; } // 0: somebody took it out: the gate is ours
static void gate_wait2(struct cpu *c) {
  U id = c->id, bit = 1u << id; volatile U *turn = &node_[id].turn; int slept = 0; u first = since(), from = first; __atomic_store_n(turn, 0, 5); __atomic_fetch_or(&gate_who.lookers, bit, 5);
#ifdef LOCKS
  int naps = 0;
#endif
  for (U i = 0;; i++) { U t = __atomic_load_n(turn, __ATOMIC_ACQUIRE); if (t == 2) break;
    if (t == 1 || !(i & 31)) { if (t == 1) __atomic_compare_exchange_n(turn, &t, 0, 0, 5, 5); if (gate_take()) { gate_leave(bit); break; } } // nobody can hand over a gate that we hold
    answer(); pause_(); if (i & 7) continue; u now = since();
    if (now - first > HUNGRY && !gate_who.hungry) { U none = 0; __atomic_compare_exchange_n(&gate_who.hungry, &none, id + 1, 0, 5, 5); }
    if (now - from < looks) continue;
    if (!gate_leave(bit)) { while (__atomic_load_n(turn, __ATOMIC_ACQUIRE) != 2) { answer(); pause_(); } break; }
    __atomic_fetch_or(&waits, bit, 5); if (gate && c->asked == c->done) { EXIT("sleep at the gate"); if (late) leave(c); k_sleep(); slept = 1; NAPPED } __atomic_fetch_and(&waits, ~bit, 5);
    from = since(); __atomic_fetch_or(&gate_who.lookers, bit, 5); i = -1u; }
  if (gate_who.hungry == id + 1) __atomic_store_n(&gate_who.hungry, 0, 5);
#ifdef LOCKS
  got_in(first, 1, naps);
#endif
  if (slept && armed[id] && !ar(0x390)) aw(0x380, 1); // as in gate_wait
}
static void gate_open(U id) {
  U h = gate_who.hungry; if (h && gate_who.lookers >> (h - 1) & 1 && gate_leave(1u << (h - 1))) { __atomic_store_n(&node_[h - 1].turn, 2, __ATOMIC_RELEASE); return; }
  __atomic_store_n(&gate, 0, 5); U l = gate_who.lookers, w = waits;
  if (l) { U next = l & ~((2u << id) - 1), none = 0; __atomic_compare_exchange_n(&node_[__builtin_ctz(next ? next : l)].turn, &none, 1, 0, 5, 5); }
  if (w) { u now = since(); if (!l || now - gate_who.upped > HUNGRY) { gate_who.upped = now; one_up(id); } }
}
// How many processors stand at the gate now. Whoever asks holds it, and is no longer counted.
static volatile int queued; int kern_queue(void) { return gate_old ? queued : __builtin_popcount(gate_who.lookers | waits); }
static void gate_wait(struct cpu *c) {
  __atomic_fetch_add(&queued, 1, 5);
  U me_ = 1u << c->id; int slept = 0; u from = since();
#ifdef LOCKS
  u from0 = from; int naps = 0;
#endif
  came[c->id] = from;
  do while (gate || not_ours(c)) { answer(); pause_(); if (since() - from < looks) continue;
      __atomic_fetch_or(&waits, me_, 5); if (gate && c->asked == c->done) { EXIT("sleep at the gate"); if (late) leave(c); k_sleep(); slept = 1; NAPPED } __atomic_fetch_and(&waits, ~me_, 5); from = since(); }
  while (__atomic_exchange_n(&gate, 1, 5));
  __atomic_fetch_sub(&queued, 1, 5);
#ifdef LOCKS
  got_in(from0, 1, naps);
#endif
  if (slept && armed[c->id] && !ar(0x390)) aw(0x380, 1); // our program's alarm may have gone off while we slept: once more, or nobody takes its processor away
}
#ifdef LOCKS
static u forget_from[64]; static void forget_timed(int on) { struct cpu *c = me(); if (on) forget_from[c->id] = since(); else if (c->holds) part(0, forget_from[c->id]); }
#endif
// One processor at a time in the kernel.
int hv_vcpu_set_vtimer_mask(u x, int on) {
  struct cpu *c = me();
#ifdef LOOK_ONLY
  if (!on) { c->holds = 0; __atomic_store_n(&gate, 0, __ATOMIC_RELEASE); return 0; }
  while (__atomic_exchange_n(&gate, 1, 5)) while (gate) { answer(); pause_(); }
#else
#ifdef LOCKS
  if (!on) goes_out();
#endif
  if (!gate_old) { if (!on) { c->holds = 0; gate_open(c->id); pay(c->id); return 0; } if (__atomic_exchange_n(&gate, 1, 5)) gate_wait2(c);
#ifdef LOCKS
    else got_in(since(), 0, 0);
#endif
    goto in; }
  if (!on) { c->holds = 0; if (waits) keep_for(c->id); __atomic_store_n(&gate, 0, 5); if (waits) one_up(c->id); pay(c->id); return 0; } // the open gate is out before we look who waits; gate_wait has the other half
  if ((saved_for && not_ours(c)) || __atomic_exchange_n(&gate, 1, 5)) gate_wait(c);
#ifdef LOCKS
  else got_in(since(), 0, 0);
#endif
#endif
  if (saved_for) saved_for = 0;
in:;
  c->holds = 1; c->look = 0; if (c->lazy != lazy_turn && BROKEN != 8) { everything(); c->lazy = lazy_turn; } pass_on(); return 0; // whoever wanted us out has seen us come out, or it would still have the lock
}
// Gets the program of the seat with this page out and waits until it is.
int hv_vcpus_exit(b *page, U n) {
  volatile u *in = (void *)page; struct cpu *c = CPU(*(u *)(page + 384)); __atomic_thread_fence(5); if (!*in) return 0;
  __atomic_store_n(&c->look, 1, 5); if (n == 2 && owe(c->id, 1)) return 0; tell_cpu(c, V_LOOK); if (BROKEN == 5 || n == 2) return 0; u from = since(); U late = 0;
  PART(1, while (__atomic_load_n(in, __ATOMIC_ACQUIRE)) { answer(); pause_(); if (asks_again(from, &late, "a program has not come out of its processor for 10 seconds; waiting on\n")) tell_cpu(c, V_LOOK); })
  return 0;
}

// ---- time: the processor's counter, measured once against the old timer chip; and the timer that ends a turn
static u tick0, wall0; static int steady = 1; static W per_tick; static u apic_per_ns; // 32.32 numbers
static U pit(void) { k_out(0x43, 0); U l = k_in(0x40); return l | k_in(0x40) << 8; }
static u since(void) { return (u)((W)(k_ticks() - tick0) * per_tick >> 32); }
u kern_clock_ns(int c) { return wall0 + since(); }
static long day_off; void kern_wall_move(u d) { wall0 += d; day_off -= (long)d; } // somebody set the clock
u mach_absolute_time(void) { return since() * 3 / 125; }
static U cmos(U r) { k_out(0x70, r); U v = k_in(0x71); return (v >> 4) * 10 + (v & 15); }
static u days(u y, u m, u d) { y -= m <= 2; u e = y / 400, o = y - e * 400, n = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1; return e * 146097 + o * 365 + o / 4 - o / 100 + n - 719468; }
static const volatile u *generation, *clock_page; // what changes when this machine is a copy: the monitor's 16 random bytes, and the page KVM writes its clock into
static void rnd_event(void);
static int apic_start(void) { u how = k_rdmsr(0x1b);
  if (x2apic) { if (!(how & 0x800)) k_wrmsr(0x1b, how |= 0x800); if (!(how & 0x400)) k_wrmsr(0x1b, how | 0xc00); if (!(k_rdmsr(0x1b) & 0x400)) return 0; }
  else if (how & 0x400) { k_wrmsr(0x1b, how & ~0xc00ul); k_wrmsr(0x1b, (how & ~0x400ul) | 0x800); } // the firmware may have left it in the way without addresses
  aw(0x80, 0); aw(0xf0, 0x121); aw(0x3e0, 0xb); aw(0x380, 0); aw(0x320, 32); return 1; }
// KVM tells the counter's speed and the day in a page of ours. Then nothing has to be waited for: the old chip is the way only where nobody tells (20 ms, a third of a small machine's start).
static struct { U v, s, n; } wall __attribute__((aligned(64)));
static int told_time(void) {
  static struct { U v, pad; u tsc, sys; U mul; signed char shift; b fl[3]; } sys __attribute__((aligned(64)));
  U c[4]; k_cpuid(0x40000000, c); if (c[1] != 0x4b4d564b) return 0; k_cpuid(0x40000001, c); if (!(c[0] & 8)) return 0;
  if (k_wrmsr(0x4b564d00, (u)&wall - 0xffffffff80000000ul) | k_wrmsr(0x4b564d01, ((u)&sys - 0xffffffff80000000ul) | 1)) return 0; clock_page = (const volatile u *)&sys;
  steady = sys.fl[0] & 1; if (!sys.mul) return 0;
  per_tick = sys.shift >= 0 ? (W)sys.mul << sys.shift : (W)sys.mul >> -sys.shift; tick0 = sys.tsc; wall0 = wall.s * 1000000000ul + wall.n + sys.sys; return 1; }
// A machine that was put aside, or a copy, wakes with the counter and KVM's clock where they stood, so the time of day is late by as long as it lay. KVM writes its clock page anew then, and asked
// again (MSR 0x4b564d00) it says when, by the host's day, that clock would have stood at 0. Asked only after the page or the generation changed. Small differences are the two clocks of the host
// drifting apart: those are left alone, as whoever keeps the time in here (chrony) sees to them. Called with the lock in hand. 1: the time of day has moved.
u kern_copy_no(void) { return generation ? generation[0] : 0; } // another one in every copy of a machine that was put aside
int kern_clock_turned(void) { static u page_[2], gen_, at_; static int met; if (!clock_page) return 0;
  u g = generation ? generation[0] : 0, t = clock_page[1], s = clock_page[2]; if (met && g == gen_ && t == page_[0] && s == page_[1]) return 0;
  const volatile U *v = (const volatile U *)clock_page; U a = v[0]; if (a & 1) return 0; __atomic_thread_fence(2); t = clock_page[1]; s = clock_page[2]; U mul = v[6]; int shift = *(const volatile signed char *)&v[7]; __atomic_thread_fence(2); if (v[0] != a) return 0; // it is being written
  int copy = met && g != gen_; W per = shift >= 0 ? (W)mul << shift : (W)mul >> -shift; if (!per || k_wrmsr(0x4b564d00, (u)&wall - 0xffffffff80000000ul) || !wall.s) { gen_ = g; page_[0] = t; page_[1] = s; met = 1; return 0; }
  u k = k_ticks(), now = since(); u host = wall.s * 1000000000ul + wall.n + s + (k > t ? (u)((W)(k - t) * per >> 32) : 0); long d = (long)(host - (wall0 + now)), jump = d - day_off; u far = jump < 0 ? -(u)jump : (u)jump, most = copy ? 20000000ul : 1000000000ul + (now > at_ ? (now - at_) / 5000 : 0);
  int first = !met; gen_ = g; page_[0] = t; page_[1] = s; met = 1; at_ = now; if (first || far <= most) { day_off = d; return 0; } wall0 += (u)jump; return 1; }
static u ns_of(u ticks) { return (u)((W)ticks * per_tick >> 32); }
static U apic_at(u *t, u *gap) { u a = k_ticks(); U v = ar(0x390); u b = k_ticks(); *t = a + (b - a) / 2; *gap = b - a; return v; } // the timer, and the counter in the middle of that reading
static volatile unsigned meets = 2000; // how often two processors hold their clocks against each other (clocks=long: 2000)
static void time_start(const char *line) {
  if (said_word(line, "loud=on")) kern_loud = 1; // Firecracker has nobody at the port our words go to
  U r1[4]; k_cpuid(1, r1); x2apic = r1[2] >> 21 & 1 && !said_word(line, "x2apic=off"); late = !said_word(line, "late=off"); once = !said_word(line, "once=off");
  if (!apic_start()) { x2apic = 0; apic_start(); }
  aw(0x380, 0xffffffff); aw(0x320, 0x10020);
  meets = said_word(line, "clocks=long") ? 2000 : 200;
  int told = told_time();
  if (told && !said_word(line, "clock=wait")) { // Both ends are read, each with the time that reading took: the error is half of both together. So it goes on until they are a twentieth of the
    // stretch, 0.2 ms at least and 20 ms at most, and begins anew from a better reading. (Before, each had to take under 5 us, and where a way out takes longer 20 ms went by, always.)
    // KVM's timer counts nanoseconds; what comes out that close to them is that.
    u t0, t1, g0, g1, ns, r = 0; U a0 = apic_at(&t0, &g0), a1; u from = t0;
    for (;;) { pause_(); if (ns_of(k_ticks() - t0) < 200000) continue; a1 = apic_at(&t1, &g1); ns = ns_of(t1 - t0); if (a0 > a1 && ns && (ns_of(g0 + g1) * 20 <= ns || ns_of(t1 - from) >= 20000000)) { r = (u)(((W)(a0 - a1) << 32) / ns); break; }
      if (g1 * 2 < g0) { a0 = a1; t0 = t1; g0 = g1; } if (ns_of(t1 - from) >= 40000000) break; }
    u one = 1ul << 32; if (r > one - one / 32 && r < one + one / 32) r = one;
    if (r) { apic_per_ns = r; aw(0x380, 0); aw(0x320, 32); return; } aw(0x380, 0xffffffff); }
  if (told) { // the timer that ends a turn, against the counter, for 0.2 ms. The host may stop us between two readings: then both ends are read again, over a longer time
    u best = 0, t0, t1, g0, g1; U a0, a1;
    for (int i = 0; i < 5; i++) { a0 = apic_at(&t0, &g0); while (ns_of(k_ticks() - t0) < 200000) pause_(); a1 = apic_at(&t1, &g1); u ns = ns_of(t1 - t0);
      if (a0 > a1 && ns) { best = ns; apic_per_ns = (u)(((W)(a0 - a1) << 32) / ns); } if (best && ns_of(g0) < 5000 && ns_of(g1) < 5000) break; best = 0; }
    if (!best) { a0 = apic_at(&t0, &g0); while (ns_of(k_ticks() - t0) < 20000000) pause_(); a1 = apic_at(&t1, &g1); if (a0 > a1) { best = ns_of(t1 - t0); apic_per_ns = (u)(((W)(a0 - a1) << 32) / best); } } // a busy host: as long as before
    aw(0x380, 0); aw(0x320, 32); if (best && apic_per_ns) return; aw(0x380, 0xffffffff); aw(0x320, 0x10020); }
  k_out(0x43, 0x34); k_out(0x40, 0); k_out(0x40, 0);
  // The timer goes round every 55 ms, and a round nobody saw (a busy host had stopped us) would make every clock in here too slow. So two stretches of 10 ms in a row must agree to a hundredth.
  U gone, before = 0, last = pit(); u t0 = k_ticks(), t1 = t0, long_ = 0, ns; U a0 = ar(0x390), a1 = a0;
  for (int i = 0; i < 20; i++) {
    u t = k_ticks(); U a = ar(0x390); gone = 0;
    while (gone < 11932) { U q = pit(); gone += (last - q) & 0xffff; last = q; }
    t1 = k_ticks(); a1 = ar(0x390);
    u each = (t1 - t) * 1000 / gone; int same = long_ && each < long_ + long_ / 100 && long_ < each + each / 100;
    if (same) { gone += before; break; }
    long_ = each; before = gone; t0 = t; a0 = a; }
  ns = (u)gone * 1000000000 / 1193182;
  aw(0x380, 0); aw(0x320, 32); apic_per_ns = ((u)(a0 - a1) << 32) / ns; if (per_tick) return;
  per_tick = (ns << 32) / (t1 - t0); tick0 = t1;
  U s = cmos(0), y = cmos(9); wall0 = (y < 24 || y > 98 ? 1767225600 : days(2000 + y, cmos(8), cmos(7)) * 86400 + cmos(4) * 3600 + cmos(2) * 60 + s) * 1000000000ul;
}
// Every touch of the timer goes out to the host. So the one that ends a turn (`c` 1) is left alone while half of it is still to come, wanted or not: a turn may end a little early, and
// one that rings for nobody costs less than all those that were stopped. `armed` is when it will ring; 0, not known, whenever it rang or somebody slept. `c` 2: it rang.
static u armed[MAX]; static u copied_n[MAX]; static void copy_count(u n) { copied_n[me()->id] += n; } static u copies(void) { copy_on = 1; return copied_n[me()->id]; }
static void arm_now(u ns) { EXIT("timer"); u n = (u)((W)ns * apic_per_ns >> 32); aw(0x380, n > 0xffffffff ? 0xffffffff : n ? n : 1); }
// `c` 3: nobody waits for this processor, it only has to ring when the first sleeper is due, at the latest. An earlier ring that is set already stays: moving it would be one more way out.
int hv_vcpu_set_vtimer_offset(u c, u ns) { u *a = &armed[me()->id]; if (c == 2) { *a = 0; return 0; } if (c == 1) { if (!ns) return 0; u t = k_ticks(), all = (u)((W)(ns << 32) / (u)per_tick); if (*a > t + all / 2 && *a <= t + (all + all / 8 > (u)(((W)1600000 << 32) / (u)per_tick) ? all + all / 8 : (u)(((W)1600000 << 32) / (u)per_tick))) return 0; *a = t + all; } else if (c == 3) { u t = k_ticks(), all = (u)((W)(ns << 32) / (u)per_tick); if (*a > t && *a <= t + all) return 0; *a = t + all; } else *a = 0;
  if (c && !arm_held && me()->holds) { owed[me()->id].arm = ns; return 0; }
  if (!ns) { EXIT("timer"); aw(0x380, 0); return 0; } arm_now(ns); return 0; }
static u look_most;
static u kept[2]; // two numbers of odd.blood's
// a stray access on purpose, only with the option `stray`: 0xfff6 reads, 0xfff7 writes, 0xfff8 runs what lies at an address of the program; 0xfff9 keeps one that the next int3 reads
static int stray; static u later; static void strayed(H r, u v) { if (r == 0xfffb) stray = 1; else if (!stray) return; else if (r == 0xfff9) later = v; else if (r == 0xfffa) { if (later) (void)*(volatile b *)later; } else if (r == 0xfff6) (void)*(volatile b *)v; else if (r == 0xfff7) *(volatile b *)v = 1; else if (r == 0xfff8) ((void (*)(void))v)(); }
int hv_vcpu_set_sys_reg(u c, H r, u v) { if (r == 0) k_tell((void *)c); else if (r == 1) nobody_has(v); else if (r == 2) memcpy((u *)v + 256, pml4 + 256, 2048); else if (r == 4) look_most = v; else if (r == 5) gate_old = v; else if (r == 6) me()->frame = c; else if (r == 8) aside_(v); else if (r == 9) sends_held = v; else if (r == 10) arm_held = v; else if (r >= 0xfff6) strayed(r, v); if (r == 0xfff2 || r == 0xfff3) kept[r & 1] = v; return 0; }
// Under a monitor every CPUID goes out to the host: each leaf is asked once and kept. Only used with the lock in hand.
static U *known(u leaf) { static struct { u leaf; U c[4]; } row[64]; static U n; U i = 0; while (i < n && row[i].leaf != leaf) i++; if (i == n) { if (n == 64) i = 63; else n++; U *c = row[i].c; row[i].leaf = leaf; EXIT("cpuid"); __asm__ volatile("cpuid" : "=a"(c[0]), "=b"(c[1]), "=c"(c[2]), "=d"(c[3]) : "a"((U)leaf), "c"((U)(leaf >> 32))); } return row[i].c; }
int hv_vcpu_get_sys_reg(u leaf, H r, u *v) { if (leaf == 0xfff6) { *v = stray; return 0; } if (leaf == 0xfff8) { *v = r == 0 ? asks_n : r == 1 ? sent_n : r == 2 ? spared_n : r == 4 ? asides_n : r == 5 ? alls_n : r == 6 ? once_n : r == 7 ? others_owe() : r == 8 ? copies() : r == 9 ? fulls_n : r == 10 ? fews_n : (u)x2apic; return 0; } if (leaf == 0xfff2 || leaf == 0xfff3) { *v = kept[leaf & 1]; return 0; } if (leaf == 0xfff1) { *v = r ? has_aux : n_cpus; return 0; } if (leaf == 0xfff4) { *v = LAZY_END - lazy_next; return 0; } if (leaf == 0xfff3 + 4) { *v = news(r); return 0; } if (leaf == 0xfff0) { *v = r ? (u)per_tick : tick0; return 0; } if (leaf == 0xfff5) { extern U wide_on; *v = r ? (u)((1000000ul << 32) / (u)per_tick) : wide_on; return 0; }
  *v = known(leaf)[r & 3]; return 0; }
static void nap(u ns) { deaf_now(); if (ns < 2000) return; hv_vcpu_set_vtimer_offset(0, ns); k_sleep(); }
int usleep(U us) { u end = since() + us * 1000ul, n; while ((n = since()) < end) { answer(); nap(end - n); } return 0; }
void kern_answer(void) { if (many) answer(); } // for whoever waits for a device with the lock in hand
void kern_again_(void) { extern int kern_again; kern_again = 1; } // it is to start again, not to be switched off
u kern_first(void) { return CPU(0)->lapic; }
// the serial line speaks up when something was typed: interrupt line 4, trap 37 like the network card
static void hear(void) { if (no_line) return; k_out(0x3fc, 0xb); k_out(0x3f9, 1); volatile U *io = (volatile U *)(PHYS + 0xfec00000); io[0] = 0x11 + 8; io[4] = CPU(0)->lapic << 24; io[0] = 0x10 + 8; io[4] = 37; }
// Reading a port is a way out to the host, so the line is only asked after a device's interrupt, while it had more, and twenty times a second for a machine whose line has none.
// The count is read first: what comes in between is asked about again.
// Two processors may be here at once: whoever is told too little asks again within 50 ms.
extern volatile U dev_count; static volatile U line_at; static volatile u line_when; static volatile int line_more = 1;
static int heard(void) { if (no_line) return con_more(); U n = dev_count; u t = since(); if (!line_more && n == line_at && t - line_when < 50000000) return 0; line_at = n; line_when = t; EXIT("port"); return line_more = k_in(0x3fd) & 1; }
u kern_since(void) { return since(); }
// for count.blood: 0 bytes in rows that are in use, 1 bytes given back and waiting, 2 pages of lazy stretches that are there
u kern_lives(int k) { if (k == 2) return lazy_live; u all = 0; for (int r = 0; r < 256; r++) for (u *p = spare[r]; p; p = (u *)p[2]) all += row_size(r); for (struct run *r = runs; r; r = r->next) all += r->n; all += lazy_spares * 4096; return k ? all : used - all; }
// how many of n table entries (512 at most) have a page, two at a time. Not those marked with 0x800 (E_NOUGHT), which only show the page of zeros: both bits are added up in one sum, the marks from its bit 11 on
u kern_here(const u *q, u n) { v16 s = {0, 0}, both = {0x801, 0x801}; u i = 0; for (; i + 2 <= n; i += 2) s += *(const v16 *)(q + i) & both; u all = s[0] + s[1]; if (i < n) all += q[i] & 0x801; return (all & 0x7ff) - (all >> 11); }
// the 512 counts of a wide page, four at a time: n more each, or one less each if none of them is on its last. Whether that was done
typedef U v4u __attribute__((vector_size(16), aligned(1), may_alias));
// one count of a page's users, in one piece; what it is then. And all of a wide page's so
U kern_count(U *p, int n) { return __atomic_add_fetch(p, n, 5); }
void kern_all_count(U *r, U n) { for (int i = 0; i < 512; i++) __atomic_fetch_add(r + i, n, 5); }
void kern_all_more(U *r, U n) { v4u more = {n, n, n, n}; for (int i = 0; i < 512; i += 4) *(v4u *)(r + i) += more; }
int kern_all_less(U *r) { v4u one = {1, 1, 1, 1}, two = {2, 2, 2, 2}, low = {0, 0, 0, 0}; for (int i = 0; i < 512; i += 4) low |= *(v4u *)(r + i) - two; if ((low[0] | low[1] | low[2] | low[3]) >> 31) return 0; for (int i = 0; i < 512; i += 4) *(v4u *)(r + i) -= one; return 1; }
u kern_heap(void) { return heap_size; } u kern_used(void) { return used; }
// descriptor 0 is the serial line, those from SOCK on are sockets of ip.blood, which also says when it next has to be asked
#define SOCK 0x1000000
extern int kern_so_ready(int), kern_wg_owed(void); extern void kern_ip_turn(void); extern u kern_ip_due(void); extern int kern_so_close(int);
int poll(U *p, U n, int ms) {
  u end = since() + ms * 1000000ul, t;
  for (;;) { int k = 0, line = 0; answer(); kern_ip_turn();
    for (U i = 0; i < n; i++) { U want = p[2 * i + 1] & 0xffff, r = 0; int fd = p[2 * i]; if (fd >= SOCK) r = kern_so_ready(fd) & (want | 0x418); else { line = 1; if (heard()) r = 1; } p[2 * i + 1] = want | r << 16; k += r != 0; }
    if (k) return k; if ((t = since()) >= end || kern_wg_owed()) return 0;
    u d = end - t, w = kern_ip_due(); if (line && d > 50000000) d = 50000000; // its interrupt wakes us, this is only for a machine that has none
    w = w > t ? w - t : 2000; if (d > w) d = w; if (d > 100000000) d = 100000000; nap(d < 2000 ? 2000 : d); } }
// What the devices have to say. Their interrupts all go to the first processor, which counts them (boot.S). If it has no time, the seat that
// watches is woken; in either case the network has its turn under the lock (net_turn in x86.blood). What a program's own call moved in the
// network counts as news too: another seat's program may wait for just that.
extern volatile U dev_count; static U dev_seen, dev_sent; static volatile U watcher; static int moved; void kern_moved(void) { moved = 1; }
extern int kern_ip_owed(void);
static u news(H done) { if (done) { moved = 0; return 0; } U n = dev_count; int r = n != dev_seen || moved || kern_ip_owed(); if (n != dev_seen) rnd_event(); dev_seen = n; return r; }
static int pass_on(void) { U n = dev_count, k = watcher; if (n == dev_sent) return 0; dev_sent = n; if (!k || k == me()->id + 1) return 1; wake(k - 1); return 0; }
// A seat without a program sleeps until its bell rings, the time comes, or a device has something; `in` 1: the serial line is awaited, 2: this seat watches the devices.
// Interrupts are off from the look at the bell until the very step that sleeps.
// Before it sleeps it looks for a moment: getting a sleeping processor up takes an interrupt and two ways through the host. How long follows Linux's haltpoll: nothing at first; when
// a rest was over within LOOK_MOST the next look is longer, twice as long up to that; when a rest took longer, half as long, and below LOOK_LEAST none. So a processor that is idle for
// long wastes at most 20 + 10 + 5 us once. While it looks it does not count as asleep (page + 256), so whoever rings writes a word and sends no interrupt; the bell is looked at again
// after it counts as asleep, so none is missed. Option look=off.
#define LOOK_MOST 20000ul
#define LOOK_LEAST 5000ul
static u look_most = LOOK_MOST; static struct { u ns, pad[7]; } look_[MAX] __attribute__((aligned(64)));
static void look_first(volatile u *bell, u in, u came, u end) { u n = look_[me()->id].ns; if (!n || !look_most) return; u stop = came + n; if (stop > end) stop = end; if (in & 2) { u due = kern_ip_due(); if (due < stop) stop = due; }
  volatile U *had = in & 2 ? (volatile U *)&dev_seen : (volatile U *)&dev_sent; while (!__atomic_load_n(bell, 5) && dev_count == *had && since() < stop) { answer(); pause_(); } }
static void look_learn(u rest) { u *n = &look_[me()->id].ns; if (rest <= *n) return; if (rest <= look_most) *n = *n ? *n * 2 > look_most ? look_most : *n * 2 : LOOK_LEAST; else *n = *n / 2 < LOOK_LEAST ? 0 : *n / 2; }
extern int blk_out(void); static volatile U looker; // the one that looks for a flush that is out (virtio.c)
int select(int n, b *page, u ns, u in, u t0) {
  u out_from = 0; U me_ = me()->id + 1;
  volatile u *bell = (void *)(page + 128); u came = since(), end = ns ? came + ns : -1ul, t; int r = 0;
  if (in & 2) __atomic_store_n(&watcher, me()->id + 1, 5); look_first(bell, in, came, end); __atomic_add_fetch((u *)(page + 256), 1, 5);
  for (;;) { answer(); if (__atomic_load_n(bell, 5)) break; if ((in & 1) && heard()) { r = 1; break; } t = since(); if (t >= end) break;
    u to = end; if (in & 2) { u due = kern_ip_due(); if (dev_count != *(volatile U *)&dev_seen || t >= due) break; if (due < to) to = due; } else if (pass_on()) break;
    u left = to == -1ul ? 0 : to - t; if ((in & 1) && (!left || left > 50000000)) left = 50000000; if (blk_out()) { U none = 0; if (looker == me_ || __atomic_compare_exchange_n(&looker, &none, me_, 0, 5, 5)) { if (blk_out() == 2) break; if (!out_from) out_from = t; if (t - out_from < 2000000) { pause_(); continue; } if (!left || left > 50000) left = 50000; }
      else if (!left || left > 1000000) left = 1000000; } // the one that looks may be giving it up right now
    else if (looker == me_) __atomic_store_n(&looker, 0, 5); // before a long sleep: the next flush needs somebody who is awake
    if (left && left < 2000) { pause_(); continue; } // the line's interrupt wakes us, this is only for a machine that has none
    if (left) hv_vcpu_set_vtimer_offset(0, left); deaf_now(); if (late) leave(me()); k_sleep(); hv_vcpu_set_vtimer_offset(2, 0); }
  if (looker == me_) __atomic_store_n(&looker, 0, 5);
  if (in & 2) __atomic_store_n(&watcher, 0, 5);
  __atomic_sub_fetch((u *)(page + 256), 1, 5); look_learn(since() - came); return r;
}
// ---- random numbers: random.h, with what this processor has for them
static int hw_word(u *v) { static int has = -1; if (has < 0) { U c[4]; k_cpuid(1, c); has = c[2] >> 30 & 1; k_cpuid(0, c); if (c[0] >= 7) { k_cpuid(7, c); has |= (c[1] >> 18 & 1) << 1; } }
  b ok = 0; if (has & 2) for (int i = 0; i < 10 && !ok; i++) __asm__ volatile("rdseed %0; setc %1" : "=r"(*v), "=qm"(ok) :: "cc"); if (has & 1) for (int i = 0; i < 10 && !ok; i++) __asm__ volatile("rdrand %0; setc %1" : "=r"(*v), "=qm"(ok) :: "cc"); if (!ok) *v = k_ticks(); return ok; }
#define RND_ALL MAX
#define RND_ME (many ? me()->id : 0)
#include "random.h"

// ---- the disk with the tree, one of virtio.c's
extern int blk_count(const char *line, u none), blk_do(int k, int write, u at, void *to, u n); static int tree_disk = -1;
static void disk_read(u at, void *to, u n) { if (blk_do(tree_disk, 0, at, to, n)) { kern_said("the disk would not be read\n"); _exit(95); } }
static void disk_get(u at, void *to, u n) { // any stretch
  static b part[4096] __attribute__((aligned(4096)));
  while (n) { u in = at % 4096, k = 4096 - in; if (!in && n >= 4096) { k = n & -4096ul; if (k > 1 << 20) k = 1 << 20; disk_read(at, to, k); } else { if (k > n) k = n; disk_read(at - in, part, 4096); memcpy(to, part + in, k); } at += k; to = (b *)to + k; n -= k; }
}

// ---- the tree: one image in memory, laid out by pack.py, that answers as a folder of macOS would
struct ent { U kind, mode, first, count; u size, mtime, data; U name, len, up, pad; };
static const b *img; static const struct ent *ents; static const char *names; static int quiet_in;
static const struct ent *seek(const char *p) {
  const struct ent *e = ents; if (!e) return 0;
  while (*p) { while (*p == '/') p++; if (!*p) break; u n = 0; while (p[n] && p[n] != '/') n++; if (e->kind != 4) return 0;
    U lo = e->first, hi = lo + e->count; const struct ent *f = 0;
    while (lo < hi) { U m = (lo + hi) / 2; const struct ent *x = ents + m; int c = memcmp(p, names + x->name, n < x->len ? n : x->len); if (!c) c = n < x->len ? -1 : n > x->len; if (!c) { f = x; break; } if (c < 0) hi = m; else lo = m + 1; }
    if (!f) return 0; e = f; p += n; }
  return e;
}
static int told(const struct ent *e, b *s) { if (!e) return -1; memset(s, 0, 144); *(H *)(s + 4) = e->mode | (e->kind == 4 ? 0x4000 : e->kind == 10 ? 0xa000 : 0x8000); *(u *)(s + 48) = e->mtime / 1000000000; *(u *)(s + 56) = e->mtime % 1000000000; *(u *)(s + 64) = *(u *)(s + 48); *(u *)(s + 96) = e->size; return 0; }
int open(const char *p, int f, ...) { const struct ent *e = seek(p); return e ? 1000 + (int)(e - ents) : -1; }
int close(int fd) { return fd >= SOCK ? kern_so_close(fd) : 0; }
int fstatat(int d, const char *p, b *s, int f) { return told(seek(p), s); }
int fstat(int fd, b *s) { if (fd >= 1000) return told(ents + fd - 1000, s); memset(s, 0, 144); if (fd == 0 && quiet_in) { *(H *)(s + 4) = 0x2000; *(U *)(s + 24) = 0x3000002; } else *(H *)(s + 4) = 0x1000; return 0; }
long pread(int fd, void *to, u n, long off) { const struct ent *e = ents + fd - 1000; if (off >= e->size) return 0; if (n > e->size - off) n = e->size - off; if (img) memcpy(to, img + e->data + off, n); else disk_get(e->data + off, to, n); return n; }
long freadlink(int fd, void *to, u n) { return pread(fd, to, n, 0); }
struct dir { U at, end; b d[300]; };
void *fdopendir(int fd) { struct dir *d = malloc(sizeof *d); const struct ent *e = ents + fd - 1000; d->at = e->first; d->end = e->first + e->count; return d; }
void *readdir(struct dir *d) { if (d->at == d->end) return 0; const struct ent *e = ents + d->at++; *(H *)(d->d + 18) = e->len; d->d[20] = e->kind; memcpy(d->d + 21, names + e->name, e->len); return d->d; }
int closedir(void *d) { free(d); return 0; }
long read(int fd, b *to, u n) { u k = 0; while (k < n && heard()) to[k++] = no_line ? con_take() : k_in(0x3f8); return k; }

// ---- what only macOS has
int OSAtomicCompareAndSwap32Barrier(U old, U new, U *at) { return __sync_bool_compare_and_swap(at, old, new); }
long OSAtomicAdd64Barrier(long n, long *p) { if (!n && many) answer(); // who adds nothing is waiting for something
  return __atomic_add_fetch(p, n, 5); }
int *__error(void) { return &err; }
void sys_icache_invalidate(void *p, u n) {}
NO(proc_pid_rusage) NO(realpath) 
NO(openat) NO(pwrite) NO(ftruncate) NO(fchmod) NO(fchmodat) NO(mkdirat) NO(symlinkat) NO(linkat) NO(unlinkat) NO(renameatx_np) NO(readlinkat) NO(utimensat) NO(futimens) NO(fsync) NO(sync)
NO(hv_vm_map) NO(hv_vm_unmap) NO(hv_vcpu_create) NO(hv_vcpu_destroy) NO(hv_vcpu_get_reg) NO(hv_vcpu_set_reg) 

// ---- the other processors: who there is, and how they start
static b ids[256]; static U n_ids; static u msrs[8]; static u cr4_;
static const U same[] = {0xc0000081, 0xc0000082, 0xc0000084, 0x277}; // syscall's three, and what kinds of memory there are
static void seen(U id, U on) { if ((on & 1) && id < 255 && n_ids < 256) { for (U i = 0; i < n_ids; i++) if (ids[i] == id) return; ids[n_ids++] = id; } }
static int sums(const b *p, u n) { b s = 0; while (n--) s += *p++; return s == 0; }
#define AT(a) ((const b *)(PHYS + (a)))
#define U4(p) (*(const U *)(p))
static const b *find(const char *w, u n, u from, u to, u step, u len) { for (; from < to; from += step) if (!memcmp(AT(from), w, n) && sums(AT(from), len)) return AT(from); return 0; }
// Where the monitor puts 16 new random bytes for every copy: ADDR of the device VMGENCTR, a package of two numbers, the low and the high half, each as short as it can be written
static u aml_number(const b **p) { const b *q = *p; U k = *q++, n = k == 10 ? 1 : k == 11 ? 2 : k == 12 ? 4 : k == 14 ? 8 : 0; u v = k == 1; for (U i = 0; i < n; i++) v |= (u)q[i] << 8 * i; *p = q + n; return n || k < 2 ? v : -1ul; }
static void find_generation(const b *t) { U n = U4(t + 4); if (memcmp(t, "DSDT", 4) || n < 64 || n > 1 << 20 || !sums(t, n)) return;
  for (const b *p = t + 36, *e = t + n; p + 48 < e; p++) if (!memcmp(p, "VMGENCTR", 8)) { for (const b *q = p, *l = e - 28 < p + 256 ? e - 28 : p + 256; q < l; q++) if (!memcmp(q, "\x08" "ADDR\x12", 6) && q[6] < 64 && q[7] == 2) {
    q += 8; u low = aml_number(&q), high = aml_number(&q); if (low < 0xffff0000ul && low && !(low & 7) && !high) generation = (const volatile u *)AT(low); return; } return; } }
// Switching the machine off: a word for a port, both told by ACPI. Firecracker has neither, there the end of _exit is all.
static U pm_a, pm_b, pm_ask, pm_yes, s5a, s5b; static int may_off; int kern_again;
static void find_off(const b *t, const b *f) { U n = U4(t + 4); if (U4(f + 4) < 116 || U4(f + 112) >> 20 & 1 || !U4(f + 64) || memcmp(t, "DSDT", 4) || n < 64 || n > 1 << 20 || !sums(t, n)) return;
  for (const b *p = t + 36, *e = t + n - 16; p < e; p++) if (!memcmp(p, "_S5_\x12", 5)) { p += 5; p += 1 + (*p >> 6); p++; s5a = aml_number(&p) & 7; s5b = aml_number(&p) & 7; pm_a = U4(f + 64); pm_b = U4(f + 68); pm_ask = U4(f + 48); pm_yes = f[52]; may_off = 1; return; } }
static void word_out(U port, U v) { __asm__ volatile("outw %w0, %w1" :: "a"(v), "d"(port)); } static U word_in(U port) { U v = 0; __asm__ volatile("inw %w1, %w0" : "+a"(v) : "d"(port)); return v & 0xffff; }
extern void kern_disks_off(void);
static void power_off(void) { kern_disks_off(); if (!may_off || kern_again) return; if (!(word_in(pm_a) & 1) && pm_ask && pm_yes) { k_out(pm_ask, pm_yes); for (int i = 0; i < 100000 && !(word_in(pm_a) & 1); i++); }
  word_out(pm_a, (word_in(pm_a) & 0xc3ff) | s5a << 10 | 1 << 13); if (pm_b) word_out(pm_b, (word_in(pm_b) & 0xc3ff) | s5b << 10 | 1 << 13); for (int i = 0; i < 1000000; i++) k_in(0x80); }
static void from_acpi(u at) {
  const b *r = at && at < 0xfffffff0ul && !memcmp(AT(at), "RSD PTR ", 8) ? AT(at) : 0, *t; u ebda = (u)*(const H *)AT(0x40e) << 4;
  if (!r && ebda >= 0x400 && ebda < 0xa0000) r = find("RSD PTR ", 8, ebda & -16ul, ebda + 1024, 16, 20);
  if (!r) r = find("RSD PTR ", 8, 0xe0000, 0x100000, 16, 20);
  if (!r) return; int wide = r[15] >= 2 && *(const u *)(r + 24); u list = wide ? *(const u *)(r + 24) : U4(r + 16); if (list >= 0xffff0000ul || !list) return;
  t = AT(list); if (memcmp(t, wide ? "XSDT" : "RSDT", 4)) return; U n = U4(t + 4); if (n > 65536) return;
  for (U i = 36; i + (wide ? 8 : 4) <= n; i += wide ? 8 : 4) { u a = wide ? *(const u *)(t + i) : U4(t + i); if (!a || a >= 0xffff0000ul) continue;
    if (!memcmp(AT(a), "FACP", 4) && U4(AT(a) + 4) >= 44) { u d = U4(AT(a) + 4) >= 148 ? *(const u *)AT(a + 140) : 0; if (!d) d = U4(AT(a) + 40); if (d && d < 0xffff0000ul) { find_generation(AT(d)); find_off(AT(d), AT(a)); } }
    if (memcmp(AT(a), "APIC", 4)) continue;
    const b *m = AT(a); U k = U4(m + 4); if (k > 65536 || !sums(m, k)) continue;
    for (U j = 44; j + 2 <= k && m[j + 1] >= 2; j += m[j + 1]) if (m[j] == 0 && m[j + 1] >= 8) seen(m[j + 3], U4(m + j + 4)); else if (m[j] == 9 && m[j + 1] >= 16) seen(U4(m + j + 4), U4(m + j + 8)); }
}
static void from_mp(void) { // Intel's older table, for machines without ACPI. Its length counts, since some makers leave the number of entries at 0
  const b *f = find("_MP_", 4, 0x9fc00, 0x100000, 16, 16); u ebda = (u)*(const H *)AT(0x40e) << 4;
  if (!f && ebda >= 0x400 && ebda < 0xa0000) f = find("_MP_", 4, ebda & -16ul, ebda + 1024, 16, 16);
  if (!f) return; u a = U4(f + 4); if (!a || a >= 0xffff0000ul) return; const b *t = AT(a), *e = t + 44; if (memcmp(t, "PCMP", 4) || !sums(t, *(const H *)(t + 4))) return;
  while (e < t + *(const H *)(t + 4)) { if (e[0] == 0) { seen(e[1], e[3]); e += 20; } else e += 8; }
}
#define TSS 12288
static void own_tables(struct cpu *c) { // each has its own descriptors and task state, since the processor writes into them
  static b first[TSS] __attribute__((aligned(4096))); if (!c->tss) c->tss = (u)first; u t = c->tss; // with a list of 65536 ports, and a byte that ends it
  *(u *)(t + 4) = c->trap_top; *(u *)(t + 36) = c->trap_top; *(u *)(t + 44) = t + 9216; *(u *)(t + 52) = t + 10240; *(u *)(t + 60) = t + 12272; *(u *)(t + 12272) = (u)c; *(H *)(t + 102) = 0xffff; *(b *)(t + 104 + 8192) = 0xff; c->pkru = -1; c->odd = -1ul;
  memcpy(c->gdt, gdt, 40); c->gdt[5] = 0x2068 | (t & 0xffffff) << 16 | 0x89ul << 40 | (t >> 24 & 255) << 56; c->gdt[6] = t >> 32; c->gdt[7] = c->gdt[8] = 0; c->gdtr.n = 71; c->gdtr.at = (u)c->gdt; k_enter_as(&c->gdtr, 40);
}
static volatile U clock_gate; static volatile u clock_last; static volatile U clock_bad;
// Two processors read their counters in turn: each has to see more than the other saw before it.
static void clocks_meet(void) { for (U i = 0; i < meets; i++) { while (__atomic_exchange_n(&clock_gate, 1, 5)) pause_(); u t = k_ticks(); if (t < clock_last) clock_bad = 1; clock_last = t; __atomic_store_n(&clock_gate, 0, 5); pause_(); } }
extern u kern_cpu(u, u); extern U wide_on;
static U can[3]; static void offers(U *o) { U r[4]; k_cpuid(1, r); o[0] = r[2] & ~(1u << 27); k_cpuid(7, r); o[1] = r[1]; k_cpuid(13, r); o[2] = r[0] & wide_on; } // not whether xsave is switched on already
// What keeps one program from steering this kernel's guesses, or reading what they leave: the same as Linux 6.1 switches on, by what the processor says of itself.
// Not made: page tables apart (Meltdown), safe returns (AMD Zen 1 to 4), retpolines (Intel before 2019). A processor that needs one says so at the start.
extern b card_of[256]; b bhi_soft, buffers_leak, refill = 1; // `refill`: the places calls come back to are forgotten at each change of program, unless the processor keeps guesses apart itself (Linux 6.1: only with retpolines, lfence and the old IBRS)
static void guards_on(int first) {
  U c[4], d[4] = {0}; k_cpuid(0, c); U top = c[0]; int intel = c[1] == 0x756e6547, amd = c[1] == 0x68747541 || c[1] == 0x6f677948; if (top < 7) return;
  k_cpuid(7, c); u says = c[3] >> 29 & 1 ? k_rdmsr(0x10a) : 0, on = 0; if (c[0] >= 2) __asm__ volatile("cpuid" : "=a"(d[0]), "=b"(d[1]), "=c"(d[2]), "=d"(d[3]) : "a"(7), "c"(2));
  if (intel) {
    int strong = c[3] >> 26 & 1 && says >> 1 & 1; if (strong) { on = 1; refill = 0; if (!(says >> 20 & 1)) { if (d[3] >> 4 & 1) on |= 1 << 10; else bhi_soft = 1; } }
    if (c[3] >> 10 & 1 && !(says >> 5 & 1)) { buffers_leak = 1; for (U i = 0; i < 256; i++) card_of[i] = 0; }
    if (on && k_wrmsr(0x48, on)) { strong = 0; refill = 1; }
    if (first && !(says & 1)) kern_said("this processor needs page tables apart (Meltdown), which are not made here\n");
    if (first && !strong) kern_said("this processor's branch guesses are not kept apart (no enhanced IBRS)\n");
  }
  if (amd) {
    k_cpuid(0x80000000, c); U far = 0; if (c[0] >= 0x80000021) { k_cpuid(0x80000021, c); far = c[0]; }
    if (far >> 8 & 1) { far &= ~(k_wrmsr(0xc0000080, k_rdmsr(0xc0000080) | 1ul << 21) << 8); } if (far >> 8 & 1) refill = 0; else if (first) kern_said("this processor's branch guesses are not kept apart (no automatic IBRS)\n");
    if (first && !(far >> 29 & 1)) kern_said("this processor may need safe returns (SRSO), which are not made here\n");
  }
}
void ap_start(struct cpu *c) {
  U o[3]; offers(o); for (U i = 0; i < 3; i++) if ((o[i] & can[i]) != can[i]) { c->alive = 3; for (;;) __asm__ volatile("cli; hlt"); } // it can do less than the first: a program would trip over that
  c->top[0] = 0; again(); __asm__ volatile("mov %0, %%cr4" :: "r"(cr4_)); __asm__ volatile("xsetbv" :: "a"(wide_on), "d"(0), "c"(0));
  own_tables(c); k_wrfs((void *)c->fs); guards_on(0); /* after the traps are there: a register may be refused */ for (U i = 0; i < 4; i++) k_wrmsr(same[i], msrs[i]); if (k_rdmsr(0x2ff) != msrs[4]) k_wrmsr(0x2ff, msrs[4]); if (has_aux) k_wrmsr(0xc0000103, c->id); tells_start(c);
  if (!apic_start()) { c->alive = 3; for (;;) __asm__ volatile("cli; hlt"); }
  __atomic_store_n(&c->alive, 1, 5); clocks_meet(); __atomic_store_n(&c->alive, 2, 5);
  while (!crew) k_sleep();
  if (c->id < n_cpus) kern_cpu(crew, c->id);
  __atomic_add_fetch(&parked, 1, 5);
}
static void idle_us(u us) { u e = since() + us * 1000; while (since() < e) pause_(); }
static void others_start(u rsdp, const char *line) {
  int loud = 1; for (const char *c = line; *c; c++) if (!memcmp(c, "quiet", 5)) loud = 0;
  guards_on(loud);
  U c4[4], most = MAX, mine; for (const char *c = line; *c; c++) if (!memcmp(c, "maxcpus=", 8)) { most = 0; for (c += 8; *c >= '0' && *c <= '9'; c++) most = most * 10 + *c - '0'; if (!most) most = 1; if (most > MAX) most = MAX; break; }
  k_cpuid(0x80000001, c4); has_aux = c4[3] >> 27 & 1; if (has_aux && k_wrmsr(0xc0000103, 0)) has_aux = 0; pcid_start(line); looks = said_us(line, "looks=", looks); deaf = said_us(line, "deaf=", 0) / 1000; tells_look(line); if (tells) kern_said("pvflush: the host forgets for paused processors\n"); tells_start(me());
  struct cpu *c = CPU(0); mine = c->lapic = x2apic ? ar(0x20) : ar(0x20) >> 24; from_acpi(rsdp); if (!n_ids) from_mp();
  if (n_ids < 2 || most < 2) return;
  extern void io_row(void); io_row(); // with its tree in memory nobody has looked at the PCI bus yet, and the tables below are copies
  if (!steady) { kern_said("the host's clock is not the same on every processor: only one is used\n"); return; }
  __asm__ volatile("mov %%cr4, %0" : "=r"(cr4_)); for (U i = 0; i < 4; i++) msrs[i] = k_rdmsr(same[i]); msrs[4] = k_rdmsr(0x2ff); offers(can);
  u deep = heap_size / 128 & -4096ul; if (deep > 1 << 20) deep = 1 << 20; if (deep < 1 << 18) deep = 1 << 18; // the deepest seen in the tests was 12 KB
  b *low = (b *)(PHYS + 0x10000); memcpy(low, ap_code, ap_end - ap_code); volatile u *say = (void *)(low + (ap_who - ap_code));
  for (U i = 0; i < n_ids && n_cpus < most; i++) {
    if (ids[i] == mine) continue; U k = n_cpus; c = CPU(k); memset(c, 0, 4096);
    u *top = take(4096, 4096); memset(top, 0, 4096); top[0] = TOP(pdpt) + 3; top[273] = pml4[273]; top[274] = pml4[274]; top[511] = pml4[511]; for (U r = 400; r < 510; r++) top[r] = pml4[r];
    b *stack = take(deep, 4096), *traps = take(16384, 4096), *t = take(65536 + 4096, 64) + 65536; memset(t - 65536, 0, 65536 + 4096); memcpy(t - (u)tls_size, tls_first, (u)tls_given); *(u *)t = (u)t;
    c->tss = (u)take(TSS, 4096); memset((void *)c->tss, 0, TSS); c->self = (u)c; c->fs = (u)t; c->id = k; c->lapic = ids[i]; c->trap_top = (u)traps + 16384; c->top = top; c->top_at = TOP(top);
    say[0] = (u)c; say[1] = (u)stack + deep; say[2] = TOP(top); __atomic_thread_fence(5);
    clock_last = 0; clock_bad = 0; send(ids[i], 0x4500); idle_us(10); // INIT
    for (U n = 0; n < 200 && !c->alive; n++) { send(ids[i], 0x4600 | 0x10); for (U j = 0; j < 100 && !c->alive; j++) idle_us(n ? 50 : 10); } // STARTUP, which only a processor that waits for it takes
    if (!c->alive) { send(ids[i], 0x4500); idle_us(1000); if (!c->alive) { kern_said("a processor did not start\n"); continue; } }
    if (c->alive == 3) { kern_said("a processor can do less than the first, so it is not used\n"); send(ids[i], 0x4500); idle_us(1000); continue; }
    clocks_meet(); while (c->alive != 2) pause_();
    if (clock_bad) { kern_said("a processor's clock runs apart, so it is not used\n"); send(ids[i], 0x4500); idle_us(1000); continue; }
    n_cpus++; }
}
// All processors take their seats; back when each has got up again.
int hv_vm_create(u mem) { many = 1; __atomic_store_n(&crew, mem, 5); for (U k = 1; k < n_cpus; k++) wake(k); kern_cpu(mem, 0); while (parked != n_cpus - 1) { answer(); pause_(); } many = 0; return 0; }

// ---- the start: where memory is, where the tree is, what to run
int kern_tree(void) { return ents != 0; }
static const char *kern_line_; const char *kern_line(void) { return kern_line_; }
extern b end_[]; extern void kmain(const char *job, u first, u end);
struct info { U magic, version, flags, mods; u modlist, cmdline, rsdp, map; U maps, pad; }; struct mod { u at, size, cmd, pad; }; struct span { u at, size; U type, pad; };
// boot.s mapped 4 GB; the tables for the rest come from the first stretch, which lies below that
extern u pdpt[]; static void map_high(u top) { for (u g = 4; g << 30 < top; g++) { u at = mem.s[0].lo, *t = (void *)(PHYS + at); if (at + 8192 > mem.s[0].hi || at + 4096 > 4ul << 30) { kern_said("no room for the tables of so much memory\n"); _exit(96); } mem.s[0].lo += 4096; for (int i = 0; i < 512; i++) t[i] = ((g << 30) + ((u)i << 21)) | 0x183; ((volatile u *)pdpt)[g] = at | 3; } mem.s[0].lo = (mem.s[0].lo + 65535) & -65536ul; }
#ifdef STAGES
#define STAGE(c) k_out(0x3f8, c)
#else
#define STAGE(c)
#endif
// Memory that nobody has used yet is not cleared before a program gets it, because a new machine's is empty. One that is started again without losing its memory (a reset in QEMU) has what the
// run before left there. That one wrote a mark into a page that no monitor and no kernel of ours uses: who finds it clears everything.
#define MARK_AT 0x80000ul
static int old_memory; int kern_old(void) { return old_memory; }
static void mark_look(void) { static const u say[2] = {0x6e72656b2064656cul, 0x7365647520736177ul}; volatile u *p = (volatile u *)(PHYS + MARK_AT); if (p[0] == say[0] && p[1] == say[1]) old_memory = 1; p[0] = say[0]; p[1] = say[1]; }
void machine_start(u where) {
  STAGE('a');
  struct info *I = (void *)(PHYS + where); static struct { struct info i; struct mod m; struct span s[128]; } z; const b *p = (void *)I;
  for (U i = 1536; i < 2048; i++) ((u *)(PHYS + (pdpt[0] & -4096ul)))[i] |= 0x18; again(); tlb_start(); // the last of the four GB is devices: no caching
  STAGE('b'); k_out(0x3fa, 7); own_tables(CPU(0)); STAGE('c');
  if (I->magic != 0x336ec578 && *(U *)(p + 0x202) == 0x53726448) { // Linux's zero page, told again in PVH's words
    I = &z.i; I->magic = 0x336ec578; I->version = 1; I->cmdline = *(U *)(p + 0x228) | (u)*(U *)(p + 0xc8) << 32; I->map = (u)z.s - 0xffffffff80000000ul; I->maps = p[0x1e8]; I->rsdp = *(u *)(p + 0x70);
    if (*(U *)(p + 0x21c)) { I->mods = 1; z.m.at = *(U *)(p + 0x218) | (u)*(U *)(p + 0xc0) << 32; z.m.size = *(U *)(p + 0x21c) | (u)*(U *)(p + 0xc4) << 32; I->modlist = (u)&z.m - 0xffffffff80000000ul; }
    for (U i = 0; i < I->maps && i < 128; i++) memcpy(&z.s[i], p + 0x2d0 + i * 20, 20); }
  struct mod *m = (void *)(PHYS + I->modlist);
  if (I->magic != 0x336ec578) { kern_said("started in a way we do not know\n"); _exit(96); }
  const char *line = I->cmdline ? (void *)(PHYS + I->cmdline) : ""; if (!I->mods) m = 0;
  u a = ((u)end_ - 0xffffffff80000000ul + 4095) & -4096ul, top = 0; struct span *s = (void *)(PHYS + I->map);
  // what is ours to use: memory above the kernel, without what the monitor put there for us
  if (I->version) for (U i = 0; i < I->maps && mem.n < 7; i++) { if (s[i].type != 1) continue; u lo = s[i].at, hi = lo + s[i].size; if (hi <= a) continue; if (lo < a) lo = a;
    if (hi > 512ul << 30) hi = 512ul << 30;
    u ml = m ? m->at & -4096ul : 0, mh = m ? (m->at + m->size + 4095) & -4096ul : 0;
    if (m && ml < hi && mh > lo) { if (ml > lo) { mem.s[mem.n].lo = lo; mem.s[mem.n++].hi = ml; } lo = mh; }
    if (lo < hi) { mem.s[mem.n].lo = lo; mem.s[mem.n++].hi = hi; } }
  for (u i = 0; i < mem.n; i++) for (u k = i + 1; k < mem.n; k++) if (mem.s[k].lo < mem.s[i].lo) { u x = mem.s[i].lo, y = mem.s[i].hi; mem.s[i] = mem.s[k]; mem.s[k].lo = x; mem.s[k].hi = y; }
  for (u i = 0; i < mem.n; i++) { mem.s[i].lo = (mem.s[i].lo + 65535) & -65536ul; mem.s[i].hi &= -65536ul; if (mem.s[i].hi < mem.s[i].lo) mem.s[i].hi = mem.s[i].lo; heap_size += (mem.s[i].hi - mem.s[i].lo) / 3; if (mem.s[i].hi > top) top = mem.s[i].hi; }
  if (!mem.n) { kern_said("the machine did not say how much memory it has\n"); _exit(96); }
  if (I->version) for (U i = 0; i < I->maps; i++) if (s[i].type == 1 && s[i].at <= MARK_AT && s[i].at + s[i].size >= MARK_AT + 4096) mark_look();
  STAGE('d'); map_high(top); STAGE('e');
  const char *job = 0;
  if (m && m->size > 16) { const b *z = (b *)(PHYS + m->at) + m->size - 16; if (!memcmp(z + 8, "BLOODJOB", 8)) { job = (char *)z - *(u *)z; aside = quiet_in = 1; } }
  const u *head = m ? (void *)(PHYS + m->at) : 0;
  if (m && m->size > 4096 && !memcmp(head, "BLOODFS1", 8)) img = (void *)head;
  else { // a disk, then: its names come into memory, its files when somebody reads them. With only an ext4 disk, ext4.blood brings the tree
    static u first[512] __attribute__((aligned(4096))); int n = blk_count(line, 0);
    for (int k = 0; k < n && tree_disk < 0; k++) { if (blk_do(k, 0, 0, first, 4096)) continue; if (!memcmp(first, "BLOODFS1", 8)) tree_disk = k; }
    if (tree_disk >= 0) { b *t = take(first[4], 4096); disk_get(0, t, first[4]); head = (void *)t; } else head = 0; }
  if (head) ents = (void *)((b *)head + head[2]), names = (void *)((b *)head + head[3]);
  const char *init = 0; for (const char *c = line; *c; c++) if ((c == line || c[-1] == ' ') && !memcmp(c, "init=/", 6)) init = c + 5;
  if (!job) { // from the command line, after "--": words, separated by spaces, on the serial line as a terminal; before them what init= names, as Linux does it
    static char w[4096] = "machine\0\0"; const char *c = line; u k = 9; int on = 0; if (init) { while (*init && *init != ' ' && k < 2000) w[k++] = *init++; w[k++] = 0; }
    for (; *c && k < 4000; c++) { if (!on) { if (c[0] == '-' && c[1] == '-' && c[2] == ' ') { on = 1; c += 2; } continue; } if (!w[k - 1] && !memcmp(c, "virtio_mmio.", 12)) { while (c[1] && c[1] != ' ') c++; continue; } if (*c == ' ') { if (w[k - 1]) w[k++] = 0; } else w[k++] = *c; }
    if (k == 9) { memcpy(w + 9, "/bin/sh", 7); k = 16; } if (w[k - 1]) k++; if (init) memcpy(w + k + 1, "HOME=/\0TERM=linux", 18); job = w; }
  STAGE('f'); time_start(line); STAGE('g'); no_line = k_in(0x3fd) == 0xff; others_start(I->rsdp, line); if (no_line && !con_start(line)) no_line = 2;
  { b w[64]; int n = rng_start(line, w); if (n) { kern_stir(w, n); memset(w, 0, 64); if (n >= 32) kern_random(3, 256); } } kern_stir((const b *)line, strlen(line)); kern_stir((const b *)&wall0, 8); STAGE('h'); if (!aside) hear(); kern_line_ = line;
  kmain(job, (u)&mem, top); last_words(); kern_said("the kernel tripped over itself: a number too big or an index past the end\n"); _exit(97);
}

// the list of what the kernel has, packed: its bytes to p, or how many there are
#include "config.h"
u kern_config(b *p) { u n = sizeof config_all - 16; if (p) for (u i = 0; i < n; i++) p[i] = config_all[8 + i]; return n; }
