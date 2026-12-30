// The devices of a machine as Firecracker offers it: the network card and the disks, each a page of registers and rings of requests.
// Everything above this, from ethernet frames to ext4, is Blood (ip.blood, tcp.blood, ext4.blood).
typedef unsigned long u; typedef unsigned char b; typedef unsigned U; typedef unsigned short H;
#define PHYS 0xffff888000000000ul
#define NOW __atomic_thread_fence(5)
extern void *kern_pages(u), *kern_pages_if(u), *memcpy(void *, const void *, u); extern int memcmp(const void *, const void *, u); extern void kern_said(const char *);
struct desc { u at; U len; H flags, next; }; struct avail { H flags, idx, e[]; }; struct used { H flags, idx; struct { U id, len; } e[]; };
struct q { volatile U *r; volatile H *bell; U no, n; struct desc *d; volatile struct avail *a; volatile struct used *u; H asked, seen, rung; int ev; }; // ev: each side writes down at which entry it wants to hear of the other's; rung: up to where the device was told
struct dev { volatile U *r; U irq, kind; u at; U feats, mult, where, feats_line, pulse; volatile b *com, *bell, *isr, *conf, *table; }; // com and what follows: on a PCI bus (pci.h)
static struct dev devs[32]; static int n_devs;
// Buffers that a device reads or writes come from kern_pages, malloc or the stretch of all memory: never from machine.c's lazy reservations, whose pages lie anywhere.
#ifdef EXITS
extern void kern_exits(const char *);
#define EXIT(k) kern_exits(k)
#else
#define EXIT(k)
#endif
extern void hv_stop(const char *), kern_answer(void), kern_moved(void); extern u kern_first(void);
static u phys(const void *p) { if ((u)p < PHYS || ((u)p >= 0xffffc80000000000ul && (u)p < 0xffffffff80000000ul)) hv_stop("a device was given memory that is not in one piece\n"); return (u)p >= 0xffffffff80000000ul ? (u)p - 0xffffffff80000000ul : (u)p - PHYS; }
static u number(const char **c) { u v = 0; const char *p = *c; int hex = p[0] == '0' && (p[1] | 32) == 'x'; if (hex) p += 2; for (;; p++) { U d = *p >= '0' && *p <= '9' ? *p - '0' : hex && (*p | 32) >= 'a' && (*p | 32) <= 'f' ? (*p | 32) - 'a' + 10 : 99; if (d == 99) break; v = v * (hex ? 16 : 10) + d; } *c = p; return v; }
// Large frames that come (1 sums left open, 7 up to 64 KB of a stream in one, 15 a frame over several buffers): all three or none, for one without the others is of no use to us.
#define TAKES (1u << 1 | 1u << 7 | 1u << 15)
static U fits(U f) { return (f & TAKES) == TAKES ? f : f & ~TAKES; }
#include "pci.h"
// the machine writes its devices on the command line: virtio_mmio.device=SIZE@ADDRESS:LINE
// Each interrupt of a device on this bus costs two ways out to the host if its status is read and acknowledged. The standard wants that because the line may stay up until then; QEMU's does.
// Firecracker (1.18: IrqTrigger, an eventfd that KVM turns into a pulse), our own monitor and bloodvm only pulse it, whatever the status says, and give 0 as their vendor. There nobody reads
// it. No news is lost with that: what a status can say is "look at the rings", which every turn does, and "a new configuration", which is never waited for: the size of a disk is read
// from the device whenever somebody asks for it, and a new cid comes with an event in a ring. "acks=on" brings the old way back everywhere.
extern int said_word(const char *, const char *); static int acks_on, events_off;
static int pulses(struct dev *d) { return d->com || (d->pulse && !acks_on); }
static void look(const char *c) {
  if (!n_devs) { acks_on = said_word(c, "acks=on"); events_off = said_word(c, "events=off"); }
  if (n_devs) return;
  for (; *c && n_devs < 32; c++) { if (memcmp(c, "virtio_mmio.device=", 19)) continue; c += 19; while (*c && *c != '@' && *c != ' ') c++; if (*c != '@') { if (!*c) break; continue; } c++;
    u at = number(&c); U irq = 0; if (*c == ':') { c++; irq = number(&c); }
    volatile U *r = (volatile U *)(PHYS + at); if (at < 0x100000000ul && r[0] == 0x74726976 && r[1] == 2 && r[2]) { devs[n_devs] = (struct dev){r, irq, r[2], at, 0}; devs[n_devs].pulse = r[3] == 0; devs[n_devs++].conf = (volatile b *)r + 0x100; } if (!*c) break; }
  if (!n_devs) pci_look();
}
#define EVENTS (1u << 29)
static void state(struct dev *d, U v) { if (d->com) pci_state(d, v); else d->r[0x70 / 4] = v; }
static int wake(struct dev *d, U want) { if (events_off) want &= ~EVENTS; // what both sides can do; the second word always says "as in the standard"
  if (d->com) return pci_wake(d, want); volatile U *r = d->r; r[0x70 / 4] = 0; r[0x70 / 4] = 1; r[0x70 / 4] = 3; r[0x14 / 4] = 0; d->feats = want >> 15 & 1 ? fits(r[0x10 / 4] & want) : r[0x10 / 4] & want; r[0x24 / 4] = 0; r[0x20 / 4] = d->feats; r[0x24 / 4] = 1; r[0x20 / 4] = 1; r[0x70 / 4] = 11; return r[0x70 / 4] >> 3 & 1; }
static int ring(struct q *q, struct dev *d, U no, U n) {
  volatile U *r = d->r; U most; if (d->com) most = pci_most(d, no); else { r[0x30 / 4] = no; most = r[0x34 / 4]; } if (!most) return 0; if (n > most) n = most; if (!d->com) r[0x38 / 4] = n;
  b *m = kern_pages(16384); q->r = r; q->no = no; q->n = n; q->d = (void *)m; q->a = (void *)(m + 4096); q->u = (void *)(m + 8192); q->asked = q->seen = q->rung = 0; q->bell = 0; q->ev = d->feats >> 29 & 1;
  u p[3] = {phys(m), phys(m + 4096), phys(m + 8192)}; if (d->com) { pci_ring(d, q, no, n, p); return 1; } U at[3] = {0x80, 0x90, 0xa0}; for (int i = 0; i < 3; i++) { r[at[i] / 4] = p[i]; r[at[i] / 4 + 1] = p[i] >> 32; } r[0x44 / 4] = 1; return 1; }
static void ask(struct q *q, U head) { q->a->e[q->asked % q->n] = head; NOW; q->a->idx = ++q->asked; NOW; }
// Where the numbers lie: ours behind our list, the device's behind its own. The device is only told when the entry it waits for is among the new ones: while it is still at work it finds
// the rest by itself. Firecracker looks at the two numbers but not at the flags, so without them it is rung for everything, and rings us for every frame it has sent.
#define OURS(q) (*(volatile H *)&(q)->a->e[(q)->n])
#define THEIRS(q) (*(volatile H *)&(q)->u->e[(q)->n])
extern volatile U dev_count;
// Nothing more is to be said about this ring. (Once in 65536 entries it is said all the same, which does no harm.)
static void hush(struct q *q) { if (q->ev) OURS(q) = q->seen - 1; else q->a->flags = 1; }
// The next entry after those that were taken is to be spoken of. What came while this was written down says nothing by itself: then it is as if the device had spoken.
static void listen(struct q *q) { q->a->flags = 0; if (!q->ev) { NOW; return; } OURS(q) = q->seen; NOW; if (q->u->idx != q->seen) __atomic_fetch_add(&dev_count, 1, 5); }
static int wanted(struct q *q) { NOW; if (!q->ev) return !(q->u->flags & 1); H now_ = q->asked, was = q->rung; q->rung = now_; return (H)(now_ - THEIRS(q) - 1) < (H)(now_ - was); }
static void tell(struct q *q) { if (wanted(q)) { EXIT("bell"); if (q->bell) *q->bell = q->no; else q->r[0x50 / 4] = q->no; } }
// Its line wakes us: trap 37, at the first processor. Opened before the device may begin (state 15): one that has something at once says so once, into a closed line that was lost,
// and it says nothing more until we have looked, so whoever called over vsock while the machine started waited until a key was pressed.
static void line_on(struct dev *d) { if (d->com) return; volatile U *io = (volatile U *)(PHYS + 0xfec00000); io[0] = 0x11 + d->irq * 2; io[4] = kern_first() << 24; io[0] = 0x10 + d->irq * 2; io[4] = 37; }

// ---- the network card: a frame per buffer, 12 bytes of the standard's own before each
#define N 256
#define ROOM 2048
// Long pieces of a stream: up to 64 KB in one frame, which the host cuts into packets, or takes whole when its receiver is on the same machine, and sums up itself only if it leaves the
// machine. Without them 21 MB were 15,000 frames, each copied, summed up by us and written to the host's card by itself. "frames=small" on the command line: as before.
// Their buffers, half a megabyte, are only made when the first such piece is sent, and where memory is short there are fewer or none.
#define BIGS 8
#define BIG 69632
// Frames that come: up to 64 KB of a stream in one, over as many buffers of a page as it takes. The buffers go back in the order they came, so those of a frame lie one behind the other in
// memory and it is read where it is; only one that goes over the end of the row, or whose buffers are not full, is copied together behind it. "take=small": a frame a buffer, as before.
#define RTAIL 73728
static U rx_room = ROOM, rx_k = 1; static int merged; static u rx_sum;
static struct q rx, tx; static struct dev *card; static b *bigb[BIGS]; static b big_[BIGS], big_of[N]; static int bigs, big_on, big_now; static U big_mss; static b *rxb, *txb; static H sent_seen; static H spare_[N]; static int spares;
int nic_start(const char *line, b *mac) {
  look(line); for (int i = 0; i < n_devs; i++) { struct dev *d = devs + i; if (d->kind != 1 || !wake(d, 1u << 5 | EVENTS | (said_word(line, "frames=small") ? 0 : 1u | 1u << 11) | (said_word(line, "take=small") ? 0 : TAKES)) || !ring(&rx, d, 0, N) || !ring(&tx, d, 1, N)) continue;
    merged = d->feats >> 15 & 1; rx_room = merged ? 4096 : ROOM; rxb = kern_pages(N * rx_room + (merged ? RTAIL : 0)); txb = kern_pages(N * ROOM); hush(&tx);
    big_on = (d->feats & 1) && d->feats >> 11 & 1;
    if (d->feats >> 5 & 1) for (int k = 0; k < 6; k++) mac[k] = d->conf[k]; else { static const b own[6] = {2, 0xb1, 0, 0xd0, 0, 1}; memcpy(mac, own, 6); }
    for (U k = 0; k < rx.n; k++) { rx.d[k] = (struct desc){phys(rxb + k * rx_room), rx_room, 2, 0}; ask(&rx, k); } for (U k = 0; k < tx.n; k++) spare_[spares++] = k;
    if (d->com && !pci_loud(d, 0)) { kern_said("a network card without messages is not used\n"); continue; } card = d; line_on(d); state(d, 15); tell(&rx); return 1; }
  return 0;
}
// Asking the card costs two ways out to the host, so only after an interrupt. The count is read first: one that comes in between is asked about again.
extern volatile U dev_count;
void nic_heard(void) { static U at = -1; U n = dev_count; if (n == at) return; at = n; if (card && !pulses(card)) { EXIT("ack"); U s = card->r[0x60 / 4]; if (s) card->r[0x64 / 4] = s; } }
// the next frame that came, 0 for none; it is ours until nic_done
static u nic_long(b *h, U id, U n, u *len);
u nic_take(u *len) { if (!card || rx.u->idx == rx.seen) return 0; NOW; rx_k = 1; rx_sum = 0; U id = rx.u->e[rx.seen % rx.n].id, n = rx.u->e[rx.seen % rx.n].len; if (id >= rx.n) { rx.seen++; return 0; } b *h = rxb + id * rx_room; if (merged) return nic_long(h, id, n, len); *len = n > 12 && n <= ROOM ? n - 12 : 0; return (u)(h + 12); }
// where the head of a packet of a stream begins whose sum the host vouches for, 0: none
u nic_sum(void) { return rx_sum; }
static u nic_long(b *h, U id, U n, u *len) {
  U k = *(H *)(h + 10), all = n, straight = 1; *len = 0; if (n <= 12 || n > rx_room) return (u)(h + 12); if (k > 1) { if (k > rx.n) return (u)(h + 12); if ((H)(rx.u->idx - rx.seen) < k) return 0; // the rest of it is not written down yet
    rx_k = k; for (U j = 1; j < k; j++) { U i = rx.u->e[(H)(rx.seen + j) % rx.n].id, m = rx.u->e[(H)(rx.seen + j) % rx.n].len; if (i >= rx.n || m > rx_room) return (u)(h + 12); if (i != (id + j) % rx.n || rx.u->e[(H)(rx.seen + j - 1) % rx.n].len != rx_room) straight = 0; all += m; }
    if (all > RTAIL) return (u)(h + 12); b *end = rxb + rx.n * rx_room;
    if (!straight) { b *to = end; for (U j = 0; j < k; j++) { U m = rx.u->e[(H)(rx.seen + j) % rx.n].len; memcpy(to, rxb + rx.u->e[(H)(rx.seen + j) % rx.n].id * rx_room, m); to += m; } h = end; }
    else if (id + k > rx.n) memcpy(end, rxb, all - (rx.n - id) * rx_room); }
  if (h[0] & 1) rx_sum = (u)(h + 12) + *(H *)(h + 6); else if ((h[0] & 2) && all >= 12 + 34) rx_sum = (u)(h + 12) + 14 + (h[12 + 14] & 15) * 4; *len = all - 12; return (u)(h + 12); }
static u nic_n[4]; u nic_told(u k) { return nic_n[k & 3]; }
void nic_done(void) { kern_moved(); nic_n[1]++; if (merged) { U was = rx.asked; for (U j = 0; j < rx_k; j++) { struct { U id, len; } *e = (void *)&rx.u->e[rx.seen++ % rx.n]; nic_n[0] += e->len; if (e->id < rx.n) rx.a->e[rx.asked++ % rx.n] = e->id; } nic_n[0] -= 12; NOW; rx.a->idx = rx.asked; NOW; if (was / 32 != rx.asked / 32) tell(&rx); return; } nic_n[0] += rx.u->e[rx.seen % rx.n].len > 12 ? rx.u->e[rx.seen % rx.n].len - 12 : 0; U id = rx.u->e[rx.seen++ % rx.n].id; ask(&rx, id); if (!(rx.seen % 32)) tell(&rx); }
void nic_idle(void) { static U told; if (!card) return; if ((H)(rx.asked - told) >= (events_off ? 1 : (rx.n + 7) / 8)) { told = rx.asked; tell(&rx); } if (rx.ev && OURS(&rx) != rx.seen) listen(&rx); } // only when buffers went back to it, an eighth of them at a time: it has the others meanwhile
// what the card is through with
static void nic_back(void) { while (tx.u->idx != tx.seen) { NOW; U id = tx.u->e[tx.seen++ % tx.n].id; if (id < tx.n && spares < N) { if (big_of[id]) { big_[bigs++] = big_of[id] - 1; big_of[id] = 0; } spare_[spares++] = id; } if (tx.u->idx == tx.seen) hush(&tx); } }
int nic_big_on(void) { return big_on; }
// room for a long piece, whose packets are to carry `mss` bytes each; the next nic_send is it. 0 when the card is behind: then small ones do
u nic_big(u mss) { if (!big_on || !card) return 0; if (!bigb[0]) { for (int k = 0; k < BIGS && (bigb[k] = kern_pages_if(BIG)); k++) big_[bigs++] = k; if (!bigs) { big_on = 0; return 0; } }
  for (int turn = 0; turn < 20000; turn++) { nic_back(); if (bigs && spares) { big_now = 1; big_mss = mss; return (u)(bigb[big_[bigs - 1]] + 12); } if (!turn) tell(&tx); kern_answer(); __asm__ volatile("pause"); } return 0; }
// room for a frame to send, 0 when the card is behind
u nic_room(void) { if (!card) return 0; for (int turn = 0; turn < 20000; turn++) { nic_back(); if (spares) return (u)(txb + spare_[spares - 1] * ROOM + 12); if (!turn) tell(&tx); kern_answer(); __asm__ volatile("pause"); } return 0; }
void nic_send(u n) { nic_n[2] += n; nic_n[3]++; U id = spare_[--spares];
  if (big_now) { big_now = 0; U k = big_[--bigs]; b *h = bigb[k]; big_of[id] = k + 1; U head = 34 + (h[12 + 34 + 12] >> 4) * 4; // the standard's words before the frame: the sum is open from byte 34 on, its place is 16 further
    *(u *)h = 0; *(U *)(h + 8) = 0; h[0] = 1; if (n > head + big_mss) { h[1] = 1; *(H *)(h + 2) = head; *(H *)(h + 4) = big_mss; } *(H *)(h + 6) = 34; *(H *)(h + 8) = 16;
    tx.d[id] = (struct desc){phys(h), n + 12, 0, 0}; ask(&tx, id); sent_seen = tx.asked; tell(&tx); return; } // told at once: the host carries this one while the next is laid ready
  u *h = (u *)(txb + id * ROOM); h[0] = 0; *(U *)(h + 1) = 0; tx.d[id] = (struct desc){phys(h), n + 12, 0, 0}; ask(&tx, id); }
void nic_kick(void) { if (card && tx.asked != sent_seen) { sent_seen = tx.asked; tell(&tx); } }

// ---- the card for vsock packets (device 19): ring 0 in, 1 out, 2 news. A packet in is 44 bytes of header and up to 4032 of data, each its own piece
#define VI 64
#define VO 32
#define VSLOT 16384
static struct q vrx, vtx, vev; static struct dev *vcard; static b *vrb, *vtb; static U *vevb; static H vfree_[VO]; static int vfrees; static H vtold, vrtold;
u vsk_cid(void) { volatile U *r = vcard->r; U g; u c; do { g = r[0xfc / 4]; c = (u)r[0x104 / 4] << 32 | r[0x100 / 4]; } while (r[0xfc / 4] != g); return c; }
int vsk_start(const char *line, u *cid) {
  if (vcard) return 0; look(line); for (int i = 0; i < n_devs; i++) { struct dev *d = devs + i; if (d->kind != 19 || !wake(d, 3 | EVENTS) || !ring(&vrx, d, 0, VI * 2) || !ring(&vtx, d, 1, VO * 2) || !ring(&vev, d, 2, 4)) continue;
    vrb = kern_pages(VI * 4096); vtb = kern_pages(VO * (VSLOT + 64)); vevb = kern_pages(4096); hush(&vtx); U k, n = vrx.n / 2, m = vtx.n / 2;
    for (k = 0; k < n; k++) { vrx.d[2 * k] = (struct desc){phys(vrb + k * 4096), 44, 3, 2 * k + 1}; vrx.d[2 * k + 1] = (struct desc){phys(vrb + k * 4096 + 64), 4032, 2, 0}; ask(&vrx, 2 * k); }
    for (k = 0; k < m; k++) vfree_[vfrees++] = 2 * k; for (k = 0; k < vev.n; k++) { vev.d[k] = (struct desc){phys(vevb + k), 4, 2, 0}; ask(&vev, k); }
    vcard = d; line_on(d); d->r[0x70 / 4] = 15; tell(&vrx); vrtold = vrx.asked; tell(&vev); *cid = vsk_cid();
    return d->feats >> 1 & 1 ? 2 : 1; }
  return 0; }
// 1: the host has begun anew and knows none of our connections
int vsk_heard(void) { static U at = -1; U n = dev_count; if (n != at && !pulses(vcard)) { at = n; U s = vcard->r[0x60 / 4]; if (s) vcard->r[0x64 / 4] = s; }
  int new = 0; while (vev.u->idx != vev.seen) { NOW; U id = vev.u->e[vev.seen++ % vev.n].id; if (id < vev.n) { if (((volatile U *)vevb)[id] == 0) new = 1; ask(&vev, id); } if (vev.u->idx == vev.seen) { tell(&vev); if (vev.ev) listen(&vev); } } return new; }
u vsk_take(u *len) { if (vrx.ev && vrx.u->idx == vrx.seen && OURS(&vrx) != vrx.seen) listen(&vrx); while (vrx.u->idx != vrx.seen) { NOW; U id = vrx.u->e[vrx.seen % vrx.n].id; if (id >= vrx.n || id & 1) { vrx.seen++; continue; } *len = vrx.u->e[vrx.seen % vrx.n].len; return (u)(vrb + id / 2 * 4096); } return 0; }
void vsk_done(void) { kern_moved(); U id = vrx.u->e[vrx.seen++ % vrx.n].id; ask(&vrx, id); }
// places free to send from. With few left the card is asked to speak up when it has done some
u vsk_spare(void) { for (int turn = 0; turn < 2 || vtx.u->idx != vtx.seen; turn++) { while (vtx.u->idx != vtx.seen) { NOW; U id = vtx.u->e[vtx.seen++ % vtx.n].id; if (id < vtx.n && !(id & 1) && vfrees < VO) vfree_[vfrees++] = id; } if (vfrees > 8) { hush(&vtx); break; } listen(&vtx); } return vfrees; }
u vsk_slot(void) { return (u)(vtb + vfree_[vfrees - 1] / 2 * (VSLOT + 64)); }
void vsk_send(u n) { U id = vfree_[--vfrees]; b *p = vtb + id / 2 * (VSLOT + 64); vtx.d[id] = (struct desc){phys(p), 44, n ? 1 : 0, id + 1}; if (n) vtx.d[id + 1] = (struct desc){phys(p + 64), n, 0, 0}; ask(&vtx, id); }
void vsk_kick(void) { if (vtold != vtx.asked) { vtold = vtx.asked; tell(&vtx); } if (vrtold != vrx.asked) { vrtold = vrx.asked; tell(&vrx); } }

// ---- the disks, in the order the command line names them. A request is waited for, so their queues ask for no interrupt, their lines stay shut, and nothing is acknowledged: each word to a device is a way out to the host.
// Several requests can be under way: request 0 is the one that is waited for, the others are sent and looked after later (fetch.blood). Each has three places in the
// list, its own head and its own answer, and one piece of memory: there are monitors that take no more. Everything here happens under the kernel's lock.
#define PARTS 85
struct part { struct { U kind, pad; u sector; } h; volatile b said; volatile b state; b late; }; // state: 0 free, 1 under way, 2 answered; late: see late_put
static struct { struct dev *d; struct q q; u told[4]; struct nvme *nv; int whole, part; u from, len; struct part *parts_; U parts, flying, open; int armed, bad; } disks[64]; static int n_disks = -1;
static void parts_look(void);
extern int said_word(const char *, const char *); static int fetch_on;
#define LATE_ROOM 262144
static b *way, *late_b; int blk_count(const char *line, u not) { if (n_disks < 0) { way = kern_pages(65536); fetch_on = said_word(line, "fetch=on"); look(line); n_disks = 0; for (int i = 0; i < n_nvmes; i++) { disks[n_disks].whole = n_disks; disks[n_disks++].nv = nvmes[i]; } for (int i = 0; i < n_devs && n_disks < 24; i++) { struct dev *d = devs + i; if (d->kind != 2 || (d->at && d->at == not) || !wake(d, 1u << 9 | 1u << 5 | EVENTS) || !ring(&disks[n_disks].q, d, 0, 256)) continue; hush(&disks[n_disks].q); disks[n_disks].parts_ = kern_pages(4096); disks[n_disks].parts = disks[n_disks].q.n / 3 < PARTS ? disks[n_disks].q.n / 3 : PARTS; state(d, 15); disks[n_disks].whole = n_disks; disks[n_disks++].d = d; } if (n_disks && (disks[0].nv || disks[0].d->com)) parts_look(); if (n_disks) late_b = kern_pages(LATE_ROOM); } return n_disks; }
// the size is asked for each time: the monitor may give a disk another file while we run
static u size_of(int k) { if (disks[k].nv) return disks[k].nv->size; if (disks[k].d->com) { struct dev *d = disks[k].d; b g; u n; do { g = C8(d, 21); n = (u)*(volatile U *)(d->conf + 4) << 32 | *(volatile U *)d->conf; } while (C8(d, 21) != g); return n * 512; }
  volatile U *r = disks[k].d->r; U g; u n; do { g = r[0xfc / 4]; n = ((u)r[0x104 / 4] << 32 | r[0x100 / 4]) * 512; } while (r[0xfc / 4] != g); if (!pulses(disks[k].d)) { U s = r[0x60 / 4]; if (s) r[0x64 / 4] = s; } return n; }
static u whole_size(int k) { return disks[k].len = size_of(k); }
// the same without asking the device: as it was when somebody last did, which every mount does. Asking costs three ways out or more
u blk_len(int k) { return disks[k].len; }
u blk_told(int k, int what) { return disks[k].told[what & 3]; } // reads, sectors read, writes, sectors written
u blk_size(int k) { return disks[k].part ? disks[k].len : whole_size(k); }
int blk_fixed(int k) { k = disks[k].whole; return disks[k].nv ? disks[k].nv->fixed : disks[k].d->feats >> 5 & 1; }
static void lay(int k, U i, U kind, u at, void *p, u n) { struct q *q = &disks[k].q; struct part *t = disks[k].parts_ + i; U d = i * 3; t->h.kind = kind; t->h.sector = at / 512; t->said = 255; t->state = 1;
  q->d[d] = (struct desc){phys(&t->h), 16, 1, n ? d + 1 : d + 2}; q->d[d + 1] = (struct desc){n ? phys(p) : 0, n, kind ? 1 : 3, d + 2}; q->d[d + 2] = (struct desc){phys((void *)&t->said), 1, 2, 0}; ask(q, d); }
static int late_k = -1, late_on; static volatile U late_open;
static void answers(int k) { struct q *q = &disks[k].q; while (q->u->idx != q->seen) { NOW; U i = q->u->e[q->seen++ % q->n].id / 3; if (i >= PARTS || disks[k].parts_[i].state != 1) hv_stop("a disk answered what nobody asked\n"); disks[k].parts_[i].state = 2; if (i) disks[k].flying--;
  if (disks[k].parts_[i].late) { disks[k].parts_[i].late = 0; if (disks[k].parts_[i].said) disks[k].bad = 1; disks[k].parts_[i].state = 0; disks[k].open--; late_open--; } }
  if (disks[k].armed && disks[k].flying && q->ev && OURS(q) != q->seen) listen(q); }
void blk_wait(int k, int i) { while (disks[k].parts_[i].state == 1) { answers(k); if (disks[k].parts_[i].state == 1) { kern_answer(); __asm__ volatile("pause"); } } }
// Writes that nobody waits for, between blk_late(k, 1) and blk_late(k, 0): copied, sent, and the lock is free while the disk works. What they wrote is asked for only after the next
// flush, and that is sent when all of them are answered. Everything else that is written waits for them first, and so does whoever reads or writes the same place: a disk may
// do them in any order. One that failed is told with the next flush. One disk at a time, not NVMe.
static u late_at[64], late_len[64], late_used; static U late_n, late_dumb;
static int spare_part(int k) { U i = 1; while (i < disks[k].parts && disks[k].parts_[i].state) i++; return i < disks[k].parts ? i : 0; }
static void late_tell(void) { if (late_dumb) { late_dumb = 0; tell(&disks[late_k].q); } }
static void late_end(void) { if (late_k < 0) return; late_tell(); while (late_open) { answers(late_k); if (late_open) { kern_answer(); __asm__ volatile("pause"); } } }
static int late_hits(int k, u at, u n) { if (k != late_k || !late_open) return 0; for (U i = 0; i < late_n; i++) if (at < late_at[i] + late_len[i] && late_at[i] < at + n) return 1; return 0; }
static int late_put(int k, u at, void *p, u n) {
  if (!late_on || k != late_k || n > LATE_ROOM) return 0;
  if (late_open && (late_used + n > LATE_ROOM || late_n == 64 || late_hits(k, at, n) || !spare_part(k))) late_end();
  if (!late_open) late_used = late_n = 0;
  int i = spare_part(k); if (!i) return 0;
  memcpy(late_b + late_used, p, n); disks[k].open++; disks[k].flying++; disks[k].parts_[i].late = 1; late_open++; late_dumb = 1; lay(k, i, 1, at, late_b + late_used, n);
  late_at[late_n] = at; late_len[late_n++] = n; late_used += (n + 511) & ~511ul; return 1; }
void blk_late(int k, int on) { k = disks[k].whole; if (disks[k].nv || !(disks[k].d->feats >> 9 & 1)) return; if (on && k != late_k) { late_end(); late_k = k; } late_on = on; if (!on) late_tell(); }
static int request(int k, U kind, u at, void *p, u n) { if (kind == 1 && late_put(k, at, p, n)) return 0; if (k == late_k && (kind || late_hits(k, at, n))) late_end(); if (kind == 4 && disks[k].bad) { disks[k].bad = 0; return -5; } lay(k, 0, kind, at, p, n); tell(&disks[k].q); blk_wait(k, 0); disks[k].parts_[0].state = 0; return disks[k].parts_[0].said ? -5 : 0; }
// Those that nobody waits for: an interrupt says that they are done, on the same way as the card's. A disk whose line the first of the machine's two or more
// interrupt chips does not have is only read the old way, and so are NVMe, partitions and what is on a PCI bus.
// Only with the boot word fetch=on: not reliable yet with two processors.
// Very likely the emulator's fault and not ours: in QEMU 9.0.2 cpu_clear_ignne writes the first processor's hflags2 from another thread. With that repaired 4 of 4 finished runs went
// through; 11 were planned, and none was made on a real processor.
int blk_room(int k) { return fetch_on && !disks[k].nv && !disks[k].part && !disks[k].d->com && disks[k].d->irq < 24 && disks[k].parts > 1 ? disks[k].parts - 1 - disks[k].open : 0; }
int blk_send(int k, int write, u at, void *p, u n) { if (k == late_k && (write || late_hits(k, at, n))) late_end(); U i = 1; while (i < disks[k].parts && disks[k].parts_[i].state) i++; if (i >= disks[k].parts) hv_stop("more was asked of a disk than there is room for\n"); disks[k].open++; disks[k].flying++; disks[k].told[write ? 2 : 0]++; disks[k].told[write ? 3 : 1] += n / 512; lay(k, i, write ? 1 : 0, at, p, n); return i; }
// The line is let go of before every batch: who waited with the lock (blk_wait) took answers without a word to the device, and a line that is still up says nothing new.
void blk_ring(int k) { struct dev *d = disks[k].d; struct q *q = &disks[k].q; if (!disks[k].armed) { volatile U *io = (volatile U *)(PHYS + 0xfec00000); if (!d->feats_line) { d->feats_line = 1; io[0] = 0x11 + d->irq * 2; io[4] = kern_first() << 24; io[0] = 0x10 + d->irq * 2; io[4] = 37; } disks[k].armed = 1; listen(q); } NOW; if (!pulses(d)) d->r[0x64 / 4] = 1; tell(q); }
int blk_state(int k, int i) { return disks[k].parts_[i].state == 1 ? 0 : disks[k].parts_[i].said ? 2 : 1; }
void blk_free(int k, int i) { disks[k].parts_[i].state = 0; disks[k].open--; }
// What has come. The interrupt is acknowledged before the answers are looked at, and also when there are none: otherwise the line stays up and never speaks again.
void blk_turn(void) { static U at; U n = dev_count; int rang = n != at; at = n; for (int k = 0; k < n_disks; k++) { struct q *q = &disks[k].q; if (!disks[k].armed) continue; if (rang || q->u->idx != q->seen) { if (!pulses(disks[k].d)) { EXIT("ack"); disks[k].d->r[0x64 / 4] = 1; } NOW; answers(k); } if (!disks[k].flying) { disks[k].armed = 0; hush(q); } } }
int blk_do(int k, int write, u at, void *p, u n) {
  if (disks[k].part) { if (at > disks[k].len || n > disks[k].len - at) return -5; disks[k].told[write ? 2 : 0]++; disks[k].told[write ? 3 : 1] += n / 512; return blk_do(disks[k].whole, write, at + disks[k].from, p, n); }
  // memory put together from single pages goes through a piece that a device can use
  if ((u)p >= 0xffffc80000000000ul && (u)p < 0xffffff0000000000ul) { while (n) { u m = n > 65536 ? 65536 : n; if (write) memcpy(way, p, m); int r = blk_do(k, write, at, way, m); if (r) return r; if (!write) memcpy(p, way, m); at += m; p = (b *)p + m; n -= m; } return 0; }
  if (disks[k].nv) { disks[k].told[write ? 2 : 0]++; disks[k].told[write ? 3 : 1] += n / 512; return nv_do(disks[k].nv, write, at, p, n); }
  while (n) { u m = n > 1 << 20 ? 1 << 20 : n; disks[k].told[write ? 2 : 0]++; disks[k].told[write ? 3 : 1] += m / 512; int r = request(k, write ? 1 : 0, at, p, m); if (r) return r; at += m; p = (b *)p + m; n -= m; } return 0; }
int blk_flush(int k) { k = disks[k].whole; if (disks[k].nv) return nv_flush(disks[k].nv); return disks[k].d->feats >> 9 & 1 ? request(k, 4, 0, 0, 0) : 0; }

// A flush that nobody waits for with the lock in hand: sent here, looked for by whoever has the lock (blk_came) and by one processor without a program (blk_out, in select).
// One at a time. 0 when this disk can't: then blk_flush.
static volatile int out_k = -1, out_i; // out_i 0: it is sent when the writes before it are answered (blk_late); -1: it had no place of its own, and out_said is how it went
static int out_said;
static void out_go(int k) { int i = spare_part(k); if (!i) { out_said = request(k, 4, 0, 0, 0); out_i = -1; return; } disks[k].open++; disks[k].flying++; lay(k, i, 4, 0, 0, 0); tell(&disks[k].q); out_i = i; }
int blk_flush_send(int k) { k = disks[k].whole; if (disks[k].nv || !(disks[k].d->feats >> 9 & 1) || !spare_part(k) && !(k == late_k && late_open)) return 0;
  if (k == late_k && late_open) { late_tell(); out_i = 0; } else out_go(k); __atomic_store_n(&out_k, k, 5); return 1; }
// for a processor without the lock: 0 nothing is out, 1 it is on its way, 2 the disk has answered something
int blk_out(void) { int k = __atomic_load_n(&out_k, 5), i = out_i; if (k < 0) return 0; struct q *q = &disks[k].q; return i < 0 || (i ? disks[k].parts_[i].state != 1 : !late_open) || q->u->idx != *(volatile H *)&q->seen ? 2 : 1; }
// with the lock: whether it is over. `stay`: waits for it. blk_flush_said gives its place back: 0, or an error
int blk_came(int stay) { int k = out_k; if (k < 0) return 1;
  if (!out_i) { if (stay) late_end(); else answers(k); if (late_open) return 0; if (disks[k].bad) return 1; out_go(k); }
  if (out_i < 0) return 1; if (stay) blk_wait(k, out_i); else answers(k); return disks[k].parts_[out_i].state != 1; }
int blk_flush_said(void) { int k = out_k, i = out_i, r = disks[k].bad; disks[k].bad = 0; __atomic_store_n(&out_k, -1, 5); if (i < 0) r |= out_said; else if (i) { r |= disks[k].parts_[i].said; disks[k].parts_[i].state = 0; disks[k].open--; } return r ? -5 : 0; }

// ---- partitions: a disk that begins with a table of them (GPT, or the older one) shows each as a disk of its own, after all whole ones
static void part_add(int k, int no, u from, u len) { u all = whole_size(k); if (n_disks >= 64 || !len || from >= all || len > all - from) return; disks[n_disks].whole = k; disks[n_disks].part = no; disks[n_disks].from = from; disks[n_disks++].len = len; }
static void parts_look(void) {
  int whole = n_disks; b *s = kern_pages(4096);
  for (int k = 0; k < whole; k++) { U lba = disks[k].nv ? disks[k].nv->lba : 512; if (whole_size(k) < 1 << 16 || blk_do(k, 0, 0, s, 4096) || s[510] != 0x55 || s[511] != 0xaa) continue; const b *t = s + 446;
    if (t[4] == 0xee) { if (blk_do(k, 0, lba, s, 512) || memcmp(s, "EFI PART", 8)) continue; u at = *(u *)(s + 72) * lba; U n = *(U *)(s + 80), size = *(U *)(s + 84); if (size < 128 || size > 4096 || size & 127) continue;
      for (U i = 0; i < n && i < 128; i++) { u e = at + (u)i * size; if (blk_do(k, 0, e & -512ul, s, 512)) break; const u *q = (const u *)(s + (e & 511)); if (q[0] | q[1]) part_add(k, i + 1, q[4] * lba, (q[5] - q[4] + 1) * lba); } }
    else for (int i = 0; i < 4; i++) { U one[2]; memcpy(one, s + 446 + i * 16 + 8, 8); b kind = s[446 + i * 16 + 4]; if (!(s[446 + i * 16] & 127) && kind && kind != 5 && kind != 15 && kind != 0x85) part_add(k, i + 1, (u)one[0] * lba, (u)one[1] * lba); } }
}
static int of_kind(int k) { int n = 0; for (int i = 0; i < k; i++) n += !disks[i].part && !disks[i].nv == !disks[k].nv; return n; }
// what Linux calls it, and its number: vda is 254:0 and vda1 254:1, nvme0n1 is 259:0 and what follows are counted as they were found
const char *blk_name(int k) { static char t[24]; int n = 0, w = disks[k].whole, i = of_kind(w), p = disks[k].part; if (disks[w].nv) { memcpy(t, "nvme0n1", 7); t[4] = '0' + i; n = 7; if (p) t[n++] = 'p'; } else { t[0] = 'v'; t[1] = 'd'; t[2] = 'a' + i; n = 3; } if (p) { if (p > 99) t[n++] = '0' + p / 100; if (p > 9) t[n++] = '0' + p / 10 % 10; t[n++] = '0' + p % 10; } t[n] = 0; return t; }
U blk_dev(int k) { int w = disks[k].whole, p = disks[k].part; if (disks[w].nv) return 259 << 8 | k; return 254 << 8 | (of_kind(w) * 16 + p); }
// the disk to start from: what root= names, or else the first with a file system we know
int blk_root(const char *line) {
  for (const char *c = line; *c; c++) if ((c == line || c[-1] == ' ') && !memcmp(c, "root=/dev/", 10)) for (int k = 0; k < n_disks; k++) { const char *n = blk_name(k); u l = 0; while (n[l]) l++; if (!memcmp(c + 10, n, l) && (!c[10 + l] || c[10 + l] == ' ')) return k; }
  static b s[4096] __attribute__((aligned(4096))); int best = -1; u most = 0;
  for (int k = 0; k < n_disks; k++) { if (blk_size(k) < 65536 || blk_do(k, 0, 0, s, 4096)) continue; if (!memcmp(s, "hsqs", 4) || (s[1080] == 0x53 && s[1081] == 0xef)) { if (!disks[k].part) return k; if (blk_size(k) > most) { best = k; most = blk_size(k); } } }
  return best < 0 ? 0 : best; }

// ---- random numbers from the host, once, at the start: 32 bytes of them are all a pool needs
int rng_start(const char *line, b *out) {
  look(line); for (int i = 0; i < n_devs; i++) { struct dev *d = devs + i; static struct q q; if (d->kind != 4 || !wake(d, 0) || !ring(&q, d, 0, 8)) continue; q.a->flags = 1; state(d, 15); b *m = kern_pages(4096); U got = 0;
    q.d[0] = (struct desc){phys(m), 64, 2, 0}; ask(&q, 0); tell(&q); for (int t = 0; t < 2000 && q.u->idx == q.seen; t++) sleeps(100000); if (q.u->idx != q.seen) { NOW; got = q.u->e[0].len; } state(d, 0); if (got > 64) got = 64; memcpy(out, m, got); for (int k = 0; k < 64; k++) m[k] = 0; return got; }
  return 0; }

// ---- a console without a serial chip: what is written goes out as it comes, what is typed waits in one buffer
static struct dev *con; static struct q con_in, con_out; static b *con_b; static U con_at, con_n;
extern u kern_since(void); extern int kern_loud; // the last words don't wait for a console that has gone
int con_start(const char *line) {
  look(line); for (int i = 0; i < n_devs; i++) { struct dev *d = devs + i; if (d->kind != 3 || !wake(d, 0) || !ring(&con_in, d, 0, 8) || !ring(&con_out, d, 1, 8)) continue; con_out.a->flags = 1; con_b = kern_pages(8192); if (d->com) pci_loud(d, 0); state(d, 15); con = d;
    con_in.d[0] = (struct desc){phys(con_b), 4096, 2, 0}; ask(&con_in, 0); tell(&con_in); return 1; }
  return 0; }
int con_write(const b *p, u n) { if (!con) return 0; while (n) { U m = n > 4096 ? 4096 : n; memcpy(con_b + 4096, p, m); con_out.d[0] = (struct desc){phys(con_b + 4096), m, 0, 0}; ask(&con_out, 0); tell(&con_out); u from = kern_since(); while (con_out.u->idx != con_out.asked) { if (kern_loud && kern_since() - from > 3000000000ul) return 1; kern_answer(); __asm__ volatile("pause"); } p += m; n -= m; } return 1; }
int con_more(void) { if (!con) return 0; if (con_at < con_n) return 1; if (con_in.u->idx == con_in.seen) return 0; NOW; con_n = con_in.u->e[con_in.seen++ % con_in.n].len; if (con_n > 4096) con_n = 4096; con_at = 0; if (!con_n) { ask(&con_in, 0); tell(&con_in); } return con_n != 0; }
b con_take(void) { b c = con_b[con_at++]; if (con_at == con_n) { ask(&con_in, 0); tell(&con_in); } return c; }

// ---- the balloon, of which only the reporting queue is used: stretches of pages that nobody uses, which the host may take. All its queues have to be there, or the device stays shut.
// The numbers of the last ones depend on what the device offers, not on what we take: 2 for statistics, then hints, then reports.
static struct dev *bal; static struct q bal_q;
static int bal_ring(struct q *q, struct dev *d, U no, U n, b *m, U a, U us) {
  volatile U *r = d->r; r[0x30 / 4] = no; U most = r[0x34 / 4]; if (!most) return 0; if (n > most) n = most; r[0x38 / 4] = n;
  q->r = r; q->no = no; q->n = n; q->d = (void *)m; q->a = (void *)(m + a); q->u = (void *)(m + us); q->asked = q->seen = 0; q->a->flags = 1;
  u p[3] = {phys(m), phys(m + a), phys(m + us)}; U at[3] = {0x80, 0x90, 0xa0}; for (int i = 0; i < 3; i++) { r[at[i] / 4] = p[i]; r[at[i] / 4 + 1] = p[i] >> 32; } r[0x44 / 4] = 1; return 1; }
int blk_bal_start(void) {
  for (int i = 0; i < n_devs; i++) { struct dev *d = devs + i; if (d->kind != 5) continue;
    d->r[0x14 / 4] = 0; U has = d->r[0x10 / 4]; if (!(has >> 5 & 1) || !wake(d, 1u << 5) || !(d->feats >> 5 & 1)) return 0;
    b *m = kern_pages(4096); U last = 2 + (has >> 1 & 1) + (has >> 3 & 1); static struct q none; // a page holds them all: 32 entries for ours, 8 for each of the others
    for (U k = 0; k < last; k++) if (!bal_ring(&none, d, k, 8, m + 2048 + k * 512, 128, 192)) return 0;
    if (!bal_ring(&bal_q, d, last, 32, m, 512, 1024)) return 0; d->r[0x70 / 4] = 15; bal = d; return bal_q.n == 32; }
  return 0; }
void blk_bal_put(u i, u at, u n) { bal_q.d[i & 31] = (struct desc){at, n, 3, i + 1}; }
// 1 when the host is through with them. After a second it is asked again, after three it is given up
extern u kern_since(void);
int blk_bal_send(u n) { if (!bal || !n || n > 32) return 0; bal_q.d[n - 1].flags = 2; bal_q.d[n - 1].next = 0; ask(&bal_q, 0); tell(&bal_q); u from = kern_since(); int again = 0;
  while (bal_q.u->idx != bal_q.asked) { kern_answer(); __asm__ volatile("pause"); u t = kern_since() - from; if (t > 3000000000ul) { bal->r[0x70 / 4] = 0; bal = 0; return 0; } if (t > 1000000000ul && !again) { again = 1; tell(&bal_q); } } NOW; return 1; }

// a few words that outlive a call from C into Blood: where ip.blood and ext4.blood keep their own state
static u slots[8]; u *kern_slots(void) { return slots; }
// the checksum of ext4 and its journal, which the processor knows
U kern_crc(U c, const b *p, u n) { u k = c; for (; n >= 8; n -= 8, p += 8) __asm__("crc32q %1, %0" : "+r"(k) : "m"(*(const u *)p)); U j = k; for (; n--; p++) __asm__("crc32b %1, %0" : "+r"(j) : "m"(*p)); return j; }
