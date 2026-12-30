// What a cloud machine has that Firecracker's has not: devices on a PCI bus, disks that speak NVMe, disks cut into partitions, and a console without a serial chip.
// Written from the PCI 3.0, virtio 1.2 and NVMe 1.4 standards. A machine whose command line names its devices is never asked for any of this.
extern void *memset(void *, int, u);
static inline void out32(U p, U v) { __asm__ volatile("outl %0, %w1" :: "a"(v), "d"(p)); }
static inline U in32(U p) { U v; __asm__ volatile("inl %w1, %0" : "=a"(v) : "d"(p)); return v; }
static U conf(U where, U at) { out32(0xcf8, 0x80000000 | where << 8 | (at & 0xfc)); return in32(0xcfc); }
static void conf_set(U where, U at, U v) { out32(0xcf8, 0x80000000 | where << 8 | (at & 0xfc)); out32(0xcfc, v); }
static U conf_b(U where, U at) { return conf(where, at) >> (at & 3) * 8 & 255; }

// The registers of devices may lie anywhere, above all memory too: row 274 of the top table shows them, 2 MB at a time and never cached. It is made before the first program and the
// second processor, whose tables copy it.
#define IO 0xffff890000000000ul
extern u pml4[512]; static u *io_rows; static U io_n;
void io_row(void) { if (!io_rows) { u *top = kern_pages(8192); io_rows = top + 512; top[0] = phys(io_rows) | 3; pml4[274] = phys(top) | 3; } }
static volatile b *io_at(u at, u len) {
  u first = at >> 21, last = (at + len - 1) >> 21;
  io_row();
  for (U i = 0; i + (last - first) < io_n; i++) { u k = 0; while (k <= last - first && (io_rows[i + k] >> 21 & 0x7ffffffful) == first + k) k++; if (k > last - first) return (volatile b *)(IO + ((u)i << 21) + (at & 0x1fffff)); }
  if (io_n + (last - first) >= 512) return 0; U from = io_n; for (u k = first; k <= last; k++) io_rows[io_n++] = k << 21 | 0x9b; // there, written, not cached, 2 MB
  return (volatile b *)(IO + ((u)from << 21) + (at & 0x1fffff));
}
static u bar(U where, U k) { if (k > 5) return 0; U v = conf(where, 0x10 + k * 4); if (v & 1) return 0; u at = v & ~15u; if ((v >> 1 & 3) == 2 && k < 5) at |= (u)conf(where, 0x14 + k * 4) << 32; return at; }
static void sleeps(u ns) { for (u i = 0; i <= ns / 1000; i++) __asm__ volatile("inb $0x80, %%al" ::: "al"); } // about: reading that port takes a microsecond or more, and no clock runs yet when the disks are looked for

// ---- interrupts: each goes as a message to the first processor's trap 37, which counts it (boot.S)
static int heard_by(U where, volatile b **table) {
  for (U c = conf_b(where, 0x34) & 252, n = 0; c && n < 48; n++, c = conf(where, c) >> 8 & 252) { U w = conf(where, c); if ((w & 255) != 0x11) continue;
    U t = conf(where, c + 4); u at = bar(where, t & 7); if (!at) return 0; volatile b *m = io_at(at + (t & ~7u), ((w >> 16 & 0x7ff) + 1) * 16); if (!m) return 0;
    conf_set(where, c, (w & 0x3fffffff) | 0x80000000); *table = m; return 1; } // on, and none of them held back
  return 0;
}
static void message(volatile b *t, U k) { volatile U *e = (volatile U *)(t + k * 16); e[3] = 1; e[0] = 0xfee00000 | (U)kern_first() << 12; e[1] = 0; e[2] = 37; e[3] = 0; }

// ---- virtio over PCI: the same rings, other registers
#define C8(d, at) (*(volatile b *)((d)->com + (at)))
#define C16(d, at) (*(volatile H *)((d)->com + (at)))
#define C32(d, at) (*(volatile U *)((d)->com + (at)))
static int pci_virtio(U where, struct dev *d) {
  U id = conf(where, 0) >> 16; U kind = id >= 0x1040 ? id - 0x1040 : conf(where, 0x2c) >> 16; if (id < 0x1000 || id > 0x107f || !kind) return 0;
  volatile b *part[5] = {0}; U mult = 0;
  for (U c = conf_b(where, 0x34) & 252, n = 0; c && n < 48; n++, c = conf(where, c) >> 8 & 252) { U w = conf(where, c), t = w >> 24; if ((w & 255) != 9 || t < 1 || t > 4 || part[t]) continue;
    U b_ = conf_b(where, c + 4), off = conf(where, c + 8), len = conf(where, c + 12); u at = bar(where, b_); if (!at || !len) continue; part[t] = io_at(at + off, len); if (t == 2) mult = conf(where, c + 16); }
  if (!part[1] || !part[2]) return 0; // only the old way, from before the standard
  *d = (struct dev){0, 0, kind, 0, 0}; d->com = part[1]; d->bell = part[2]; d->isr = part[3]; d->conf = part[4]; d->mult = mult; d->where = where; return 1;
}
static void pci_state(struct dev *d, U v) { C8(d, 20) = v; }
static int pci_wake(struct dev *d, U want) {
  C8(d, 20) = 0; for (int i = 0; C8(d, 20) && i < 1000000; i++) __asm__ volatile("pause");
  C8(d, 20) = 1; C8(d, 20) = 3; C32(d, 0) = 0; d->feats = C32(d, 4) & want; if (want >> 15 & 1) d->feats = fits(d->feats); C32(d, 0) = 1; U high = C32(d, 4); if (!(high & 1)) return 0;
  C32(d, 8) = 0; C32(d, 12) = d->feats; C32(d, 8) = 1; C32(d, 12) = 1; C8(d, 20) = 11; if (!(C8(d, 20) & 8)) return 0;
  C16(d, 16) = 0xffff; d->table = 0; if (!heard_by(d->where, &d->table)) d->table = 0; return 1; }
static U pci_most(struct dev *d, U no) { C16(d, 22) = no; return C16(d, 24); }
static void pci_ring(struct dev *d, struct q *q, U no, U n, u p[3]) { // chosen by pci_most
  C16(d, 24) = n; C16(d, 26) = 0xffff; for (int i = 0; i < 3; i++) { C32(d, 32 + i * 8) = p[i]; C32(d, 36 + i * 8) = p[i] >> 32; }
  q->bell = (volatile H *)(d->bell + (u)C16(d, 30) * d->mult); C16(d, 28) = 1; }
// this ring's news as message 0. 0: the device will not have it
static int pci_loud(struct dev *d, U no) { if (!d->table) return 0; message(d->table, 0); C16(d, 22) = no; C16(d, 26) = 0; return C16(d, 26) == 0; }

// ---- NVMe: a pair of rings for its keeper and one for the work. Asked and waited for, like the other disks.
struct nvme { volatile b *r; U step, lba, most, nsid; int fixed, cached; struct pairs { volatile U *sq; volatile U *cq; U n, tail, head, phase, no; } adm, io; u *list; b *one; u size; };
static int nv_go(struct nvme *v, struct pairs *q, U op, U nsid, u p1, u p2, U w10, U w11, U w12, U w13) {
  volatile U *e = q->sq + q->tail * 16; static U id; for (int i = 0; i < 16; i++) e[i] = 0; id = (id + 1) & 0x7fff; e[0] = op | id << 16; e[1] = nsid; e[6] = p1; e[7] = p1 >> 32; e[8] = p2; e[9] = p2 >> 32; e[10] = w10; e[11] = w11; e[12] = w12; e[13] = w13;
  q->tail = (q->tail + 1) % q->n; NOW; EXIT("bell"); *(volatile U *)(v->r + 0x1000 + 2 * q->no * v->step) = q->tail;
  volatile U *c = q->cq + q->head * 4; while ((c[3] >> 16 & 1) != q->phase) { kern_answer(); __asm__ volatile("pause"); } NOW; U said = c[3] >> 17; int mine = (c[3] & 0xffff) == id;
  if (++q->head == q->n) { q->head = 0; q->phase ^= 1; } *(volatile U *)(v->r + 0x1000 + (2 * q->no + 1) * v->step) = q->head; return (said & 0x7ff) || !mine ? -5 : 0; }
static int nv_ready(struct nvme *v, U want) { U to = (*(volatile u *)v->r >> 24 & 255) + 1; for (u i = 0; i < to * 5000ul; i++) { U s = *(volatile U *)(v->r + 0x1c); if (s == -1u) return 0; if ((s & 1) == want) return 1; if (s & 2 && want) return 0; sleeps(100000); } return 0; }
static void nv_pairs(struct pairs *q, U no) { b *m = kern_pages(8192); *q = (struct pairs){(void *)m, (void *)(m + 4096), 32, 0, 0, 1, no}; }
static struct nvme *nvmes[8]; static int n_nvmes;
static void pci_nvme(U where) {
  u at = bar(where, 0); if (!at || n_nvmes == 8) return; volatile b *r = io_at(at, 0x2000); if (!r) return; struct nvme base = {0}; struct nvme *v = &base; v->r = r; u cap = *(volatile u *)r;
  v->step = 4u << (cap >> 32 & 15); if (cap >> 48 & 15) return; // it cannot do pages of 4 KB
  *(volatile U *)(r + 0x14) = 0; if (!nv_ready(v, 0)) return;
  *(volatile U *)(r + 0xc) = -1u; nv_pairs(&v->adm, 0); *(volatile U *)(r + 0x24) = 31 << 16 | 31; u a = phys((void *)v->adm.sq), c = phys((void *)v->adm.cq);
  *(volatile U *)(r + 0x28) = a; *(volatile U *)(r + 0x2c) = a >> 32; *(volatile U *)(r + 0x30) = c; *(volatile U *)(r + 0x34) = c >> 32;
  *(volatile U *)(r + 0x14) = 4 << 20 | 6 << 16 | 1; if (!nv_ready(v, 1)) { kern_said("an NVMe disk does not wake up\n"); return; }
  b *w = kern_pages(4096); if (nv_go(v, &v->adm, 6, 0, phys(w), 0, 1, 0, 0, 0)) return; v->most = w[77] && w[77] < 8 ? 4096u << w[77] : 1u << 20; v->cached = w[525] & 1;
  nv_go(v, &v->adm, 9, 0, 0, 0, 7, 0, 0, 0); // one pair is enough
  nv_pairs(&v->io, 1); if (nv_go(v, &v->adm, 5, 0, phys((void *)v->io.cq), 0, 31 << 16 | 1, 1, 0, 0) || nv_go(v, &v->adm, 1, 0, phys((void *)v->io.sq), 0, 31 << 16 | 1, 1 << 16 | 1, 0, 0)) { kern_said("an NVMe disk gives no queue\n"); return; }
  static U ns[64]; U n = 0; if (nv_go(v, &v->adm, 6, 0, phys(w), 0, 2, 0, 0, 0)) ns[n++] = 1; else while (n < 64 && ((U *)w)[n]) { ns[n] = ((U *)w)[n]; n++; }
  struct pairs *shared = 0;
  for (U i = 0; i < n && n_nvmes < 8; i++) { memset(w, 0, 4096); if (nv_go(v, &v->adm, 6, ns[i], phys(w), 0, 0, 0, 0, 0) || !*(u *)w) continue; U f = *(U *)(w + 128 + 4 * (w[26] & 15)); if ((f >> 16 & 255) < 9 || (f >> 16 & 255) > 12 || (f & 0xffff)) continue; // sizes of 512 to 4096, without extra words
    if (shared) break; // one name space for each: that is what clouds give
    struct nvme *k = kern_pages(4096); *k = *v; shared = &k->io; k->nsid = ns[i]; k->lba = 1u << (f >> 16 & 255); k->size = *(u *)w * k->lba; k->fixed = w[99] & 1; k->list = kern_pages(4096); k->one = kern_pages(4096); nvmes[n_nvmes++] = k; }
}
static int nv_piece(struct nvme *v, int write, u at, b *p, U n) { u a = phys(p), p2 = 0; U in = 4096 - (a & 4095);
  if (n > in) { U left = n - in; if (left <= 4096) p2 = a + in; else { for (U i = 0; i * 4096 < left; i++) v->list[i] = a + in + (u)i * 4096; p2 = phys(v->list); } }
  u s = at / v->lba; return nv_go(v, &v->io, write ? 1 : 2, v->nsid, a, p2, s, s >> 32, n / v->lba - 1, 0); }
static int nv_do(struct nvme *v, int write, u at, b *p, u n) {
  while (n) { u off = at & (v->lba - 1); int r; u m;
    if (off || n < v->lba) { m = v->lba - off < n ? v->lba - off : n; r = nv_piece(v, 0, at - off, v->one, v->lba); if (r) return r; if (write) { memcpy(v->one + off, p, m); r = nv_piece(v, 1, at - off, v->one, v->lba); } else memcpy(p, v->one + off, m); }
    else { m = n & -(u)v->lba; if (m > v->most) m = v->most; if ((u)p & 3) { if (m > 4096) m = 4096; if (write) memcpy(v->one, p, m); r = nv_piece(v, write, at, v->one, m); if (!write && !r) memcpy(p, v->one, m); } else r = nv_piece(v, write, at, p, m); }
    if (r) return r; at += m; p += m; n -= m; }
  return 0; }
static int nv_flush(struct nvme *v) { return v->cached ? nv_go(v, &v->io, 0, v->nsid, 0, 0, 0, 0, 0, 0) : 0; }
void kern_disks_off(void) { for (int i = 0; i < n_nvmes; i++) { volatile U *cc = (volatile U *)(nvmes[i]->r + 0x14); *cc = (*cc & ~0xc000u) | 0x4000; for (int k = 0; k < 10000 && (*(volatile U *)(nvmes[i]->r + 0x1c) >> 2 & 3) != 2; k++) sleeps(100000); } } // the disk writes down what it still holds

// ---- who is there
static void pci_bus(U bus, int deep) {
  for (U s = 0; s < 32; s++) for (U f = 0; f < 8; f++) { U w = bus << 8 | s << 3 | f, id = conf(w, 0); if ((id & 0xffff) == 0xffff || !id) { if (!f) break; continue; }
      U class = conf(w, 8), type = conf(w, 12) >> 16 & 255;
      if ((type & 127) == 1) { U b2 = conf(w, 0x18) >> 8 & 255; if (b2 > bus && deep < 8) pci_bus(b2, deep + 1); }
      else if ((id & 0xffff) == 0x1af4 || class >> 8 == 0x010802) { conf_set(w, 4, (conf(w, 4) & 0xffff) | 0x406); // memory, asking by itself, and no line
        if (class >> 8 == 0x010802) pci_nvme(w); else if (n_devs < 32 && pci_virtio(w, devs + n_devs)) n_devs++; }
      if (!f && !(type & 128)) break; }
}
static void pci_look(void) { static int been; if (been++) return; U was = in32(0xcf8); out32(0xcf8, 0x80000000); U is = in32(0xcf8); out32(0xcf8, was); if (is == 0x80000000) pci_bus(0, 0); }
