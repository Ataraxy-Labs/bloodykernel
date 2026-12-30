// The kernel's random numbers, made as Linux makes them: everything that is hard to guess goes into a pool (BLAKE2s), the pool gives a 256-bit key, and the key gives the numbers (ChaCha20).
// The first 32 bytes of each request are the next key and the old one is gone, so whoever sees our memory later cannot compute what was given before. rdseed and rdrand are one thing that goes
// into the pool among others and are never handed out as they are. machine.c brings k_ticks, since, hw_words, pause_ and says where a copy shows (generation, clock_page).
static U rol(U x, int n) { return x << n | x >> (32 - n); } static U ror(U x, int n) { return x >> n | x << (32 - n); }
static void wipe(void *p, u n) { volatile b *q = p; while (n--) *q++ = 0; }
// ChaCha20, RFC 8439: one block of 64 bytes from 16 words; the counter goes on by one
static void chacha_block(U s[16], b out[64]) { U x[16]; for (int i = 0; i < 16; i++) x[i] = s[i];
#define Q(a, c, d, e) x[a] += x[c]; x[e] = rol(x[e] ^ x[a], 16); x[d] += x[e]; x[c] = rol(x[c] ^ x[d], 12); x[a] += x[c]; x[e] = rol(x[e] ^ x[a], 8); x[d] += x[e]; x[c] = rol(x[c] ^ x[d], 7);
  for (int i = 0; i < 10; i++) { Q(0, 4, 8, 12) Q(1, 5, 9, 13) Q(2, 6, 10, 14) Q(3, 7, 11, 15) Q(0, 5, 10, 15) Q(1, 6, 11, 12) Q(2, 7, 8, 13) Q(3, 4, 9, 14) }
#undef Q
  for (int i = 0; i < 16; i++) { x[i] += s[i]; memcpy(out + 4 * i, &x[i], 4); } if (!++s[12]) s[13]++; wipe(x, 64); }
static void chacha_key(U s[16], const b key[32]) { static const U word[4] = { 0x61707865, 0x3320646e, 0x79622d32, 0x6b206574 }; for (int i = 0; i < 4; i++) { s[i] = word[i]; s[12 + i] = 0; } memcpy(s + 4, key, 32); }
// BLAKE2s, RFC 7693
struct sum { U h[8]; u t; U n, out; b buf[64]; };
static const U iv[8] = { 0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19 };
static void sum_block(struct sum *s, U last) { static const b order[10][16] = { { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 }, { 14, 10, 4, 8, 9, 15, 13, 6, 1, 12, 0, 2, 11, 7, 5, 3 }, { 11, 8, 12, 0, 5, 2, 15, 13, 10, 14, 3, 6, 7, 1, 9, 4 }, { 7, 9, 3, 1, 13, 12, 11, 14, 2, 6, 5, 10, 4, 0, 15, 8 }, { 9, 0, 5, 7, 2, 4, 10, 15, 14, 1, 11, 12, 6, 8, 3, 13 },
    { 2, 12, 6, 10, 0, 11, 8, 3, 4, 13, 7, 5, 15, 14, 1, 9 }, { 12, 5, 1, 15, 14, 13, 4, 10, 0, 7, 6, 3, 9, 2, 8, 11 }, { 13, 11, 7, 14, 12, 1, 3, 9, 5, 0, 15, 4, 8, 6, 2, 10 }, { 6, 15, 14, 9, 11, 3, 0, 8, 12, 2, 13, 7, 1, 4, 10, 5 }, { 10, 2, 8, 4, 7, 6, 1, 5, 15, 11, 9, 14, 3, 12, 13, 0 } };
  U m[16], v[16]; memcpy(m, s->buf, 64); for (int i = 0; i < 8; i++) { v[i] = s->h[i]; v[8 + i] = iv[i]; } v[12] ^= (U)s->t; v[13] ^= (U)(s->t >> 32); v[14] ^= last;
#define G(a, c, d, e, i) v[a] += v[c] + m[o[i]]; v[e] = ror(v[e] ^ v[a], 16); v[d] += v[e]; v[c] = ror(v[c] ^ v[d], 12); v[a] += v[c] + m[o[i + 1]]; v[e] = ror(v[e] ^ v[a], 8); v[d] += v[e]; v[c] = ror(v[c] ^ v[d], 7);
  for (int r = 0; r < 10; r++) { const b *o = order[r]; G(0, 4, 8, 12, 0) G(1, 5, 9, 13, 2) G(2, 6, 10, 14, 4) G(3, 7, 11, 15, 6) G(0, 5, 10, 15, 8) G(1, 6, 11, 12, 10) G(2, 7, 8, 13, 12) G(3, 4, 9, 14, 14) }
#undef G
  for (int i = 0; i < 8; i++) s->h[i] ^= v[i] ^ v[8 + i]; wipe(m, 64); wipe(v, 64); }
static void sum_add(struct sum *s, const void *at, u n) { const b *p = at; while (n) { if (s->n == 64) { s->t += 64; sum_block(s, 0); s->n = 0; } u k = 64 - s->n; if (k > n) k = n; memcpy(s->buf + s->n, p, k); s->n += k; p += k; n -= k; } }
static void sum_start(struct sum *s, const void *key, U klen, U out) { for (int i = 0; i < 8; i++) s->h[i] = iv[i]; s->h[0] ^= 0x01010000 ^ klen << 8 ^ out; s->t = 0; s->n = 0; s->out = out; if (klen) { memset(s->buf, 0, 64); memcpy(s->buf, key, klen); s->n = 64; } }
static void sum_end(struct sum *s, b *out) { s->t += s->n; memset(s->buf + s->n, 0, 64 - s->n); sum_block(s, -1u); memcpy(out, s->h, s->out); wipe(s, sizeof *s); }

// `sure` counts the bits nobody can know, up to 256; from then on it is `ready` and never goes back. Its own gate: two processors with one key would give the same numbers.
static struct sum pool; static U sure; static int started, ready; static b key[32]; static u key_at, mark, marks; static volatile U rnd_gate;
static b few_[32]; static U few_left; // what one block had left over for requests of a word; a new key throws it away, and so does a copy of the machine
// Each processor has a key of its own, drawn from the common one, so that two of them never wait for each other or share a line; only its own processor touches it, and never an
// interrupt. It holds as long as `key_turn` stands, which moves with every new common key, and before anybody can see that a copy of the machine was noticed (`copied`).
#ifndef RND_ALL
#define RND_ALL 1
#define RND_ME 0
#endif
static struct own { b key[32], few[32]; u turn; U left, pad[13]; } own_[RND_ALL] __attribute__((aligned(64))); static u key_turn = 1; static u seen_[4];
static void rnd_in(void) { while (__atomic_exchange_n(&rnd_gate, 1, 5)) pause_(); } static void rnd_out(void) { __atomic_store_n(&rnd_gate, 0, 5); }
// what the processor's own source has to say: 32 bytes. 1 if all of it came, and not one word over and over, as some processors did after a sleep
static int hardware(u v[4]) { int all = 1; for (int i = 0; i < 4; i++) all &= hw_word(&v[i]); return all && !(v[0] == v[1] && v[1] == v[2]) && v[0] != -1ul; }
// A new key from the pool and what is new now. What the pool held becomes the key of the next pool, in one direction only.
static void rekey(void) { wipe(few_, 32); few_left = 0; struct { u hw[4]; u ticks, mark; U k; } in; struct sum s; b seed[32], next[32]; memset(&in, 0, sizeof in); int whole = hardware(in.hw); if (whole) sure = 256; in.ticks = k_ticks(); in.mark = mark;
  sum_end(&pool, seed); sum_start(&s, seed, 32, 32); sum_add(&s, &in, sizeof in); sum_end(&s, next); in.k = 1; sum_start(&s, seed, 32, 32); sum_add(&s, &in, sizeof in); sum_end(&s, key);
  sum_start(&pool, next, 32, 32); key_at = since(); if (sure >= 256) ready = 1; wipe(&in, sizeof in); wipe(seed, 32); wipe(next, 32); __atomic_add_fetch(&key_turn, 1, 5); }
// A copy of this machine wakes with all of our memory, pool and key too. The monitor writes 16 new random bytes for each copy before it runs, at the place ACPI's VMGENCTR names; KVM writes
// its clock page anew. Both are looked at before every request, so there is no moment between waking and noticing.
static int unmoved(u now[4]) { if (generation) { now[0] = generation[0]; now[1] = generation[1]; } if (clock_page) { now[2] = clock_page[1]; now[3] = clock_page[2]; }
  for (int i = 0; i < 4; i++) if (now[i] != __atomic_load_n(&seen_[i], __ATOMIC_ACQUIRE)) return 0; return 1; }
static void copied(void) { u now[5] = { 0 }; if (unmoved(now) && started) return;
  __atomic_add_fetch(&key_turn, 1, 5); for (int i = 0; i < 4; i++) __atomic_store_n(&seen_[i], now[i], __ATOMIC_RELEASE); now[4] = k_ticks();
  if (!started) { sum_start(&pool, 0, 0, 32); started = 1; } sum_add(&pool, now, 40); rekey(); }
// Before the pool is ready every request takes a new key; then one a minute, sooner while the machine is young, as Linux does. A clock that went back counts as late.
static int key_old(void) { u now = since(), every = now / 2 < 1000000000ul ? 1000000000ul : now / 2 < 60000000000ul ? now / 2 : 60000000000ul; return now - __atomic_load_n(&key_at, __ATOMIC_ACQUIRE) > every; }
static void fresh_key(void) { copied(); if (!ready || key_old()) rekey(); }
// First whether this is still the same machine, then the turn: `copied` moves the turn before it writes down what it saw, so whoever sees the one sees the other.
static int own_good(struct own *o) { u now[4] = { 0 }; return __atomic_load_n(&ready, __ATOMIC_ACQUIRE) && unmoved(now) && o->turn == __atomic_load_n(&key_turn, __ATOMIC_ACQUIRE) && !key_old(); }
static void own_draw(struct own *o, U s[16], b out[64]) { chacha_key(s, o->key); chacha_block(s, out); memcpy(o->key, out, 32); }
// Where neither the generation nor the clock page is there, a copy cannot be told from its original, and a key that waited in memory would give both the same numbers. There each request first mixes
// into the key what the processor's own source says at that moment, and nothing drawn before is handed out. Without such a source it is the counter's time, and that is no promise.
static void own_mix(struct own *o) { if (generation || clock_page) return; u v[4]; hardware(v); for (int i = 0; i < 32; i++) o->key[i] ^= ((b *)v)[i]; wipe(v, 32); wipe(o->few, 32); o->left = 0; }
void kern_stir(const b *p, u n) { rnd_in(); copied(); u t = k_ticks(); sum_add(&pool, p, n); sum_add(&pool, &t, 8); rnd_out(); }
int getentropy(b *p, u n) { EXIT("random"); U s[16]; b o[64]; struct own *m = &own_[RND_ME]; int good = own_good(m);
  if (!good) { rnd_in(); fresh_key(); if (ready) { wipe(m->few, 32); m->left = 0; m->turn = key_turn; chacha_key(s, key); chacha_block(s, o); memcpy(key, o, 32); memcpy(m->key, o + 32, 32); wipe(o, 64); wipe(s, 64); good = 1; rnd_out(); } }
  if (good) { own_mix(m); if (n == 8) { if (!m->left) { own_draw(m, s, o); memcpy(m->few, o + 32, 32); m->left = 32; wipe(o, 64); wipe(s, 64); } m->left -= 8; memcpy(p, m->few + m->left, 8); wipe(m->few + m->left, 8); return 0; } own_draw(m, s, o); goto rest; }
  // from here on only before there is enough that nobody can know: with the gate, and a new key for every request
  if (n == 8) { if (!few_left) { chacha_key(s, key); chacha_block(s, o); memcpy(key, o, 32); memcpy(few_, o + 32, 32); few_left = 32; wipe(o, 64); wipe(s, 64); } few_left -= 8; memcpy(p, few_ + few_left, 8); wipe(few_ + few_left, 8); rnd_out(); return 0; }
  chacha_key(s, key); chacha_block(s, o); memcpy(key, o, 32); rnd_out();
rest:;
  u k = n < 32 ? n : 32; memcpy(p, o + 32, k); for (p += k, n -= k; n; p += k, n -= k) { chacha_block(s, o); k = n < 64 ? n : 64; memcpy(p, o, k); } wipe(o, 64); wipe(s, 64); return 0; }
// A device's interrupt or a timer that rang: when exactly, nobody planned. 64 of them count as one bit, as in Linux.
static void rnd_event(void) { mark = (mark << 7 | mark >> 57) ^ k_ticks(); if (ready || ++marks & 63) return; rnd_in(); copied(); sum_add(&pool, &mark, 8); if (sure < 256) sure++; rnd_out(); }
// For a processor without a source of its own: how long the same few steps take, 64 times, and when the caller came back from its sleep. One bit for each visit, and none if the steps always took the same.
static void shiver(void) { static u last; u t[65], other = 0; volatile u x = 0; t[0] = k_ticks(); for (int i = 1; i < 65; i++) { for (u k = 0; k < 16 + (t[i - 1] & 15); k++) x += k * x + 1; t[i] = k_ticks(); if (i > 1 && t[i] - t[i - 1] != t[i - 1] - t[i - 2]) other++; }
  u slept = t[0] - last; last = t[64]; static u slept_; sum_add(&pool, t, sizeof t); if (other > 8 && slept != slept_ && sure < 256) sure++; slept_ = slept; }
// 0 is it ready; 1 the same, after a visit to shiver; 2 the bits sure; 3 so many bits came from outside; 4 a new key now; 5 what keeps a copy from giving the numbers of its original: 1 the generation, 2 the clock page, 3 the processor's own source, asked each time, 0 nothing
u kern_random(int what, u v) { if (what == 6) return __atomic_load_n(&ready, __ATOMIC_ACQUIRE); if (what == 5) { u v[4]; return generation ? 1 : clock_page ? 2 : hardware(v) ? 3 : 0; } rnd_in(); copied(); u r = 0;
  if (what == 1 && !ready) shiver(); if (what == 3) sure = v >= 256 - sure ? 256 : sure + v; if (what == 4 || (sure >= 256 && !ready)) rekey();
  r = what == 2 ? sure : ready; rnd_out(); return r; }
