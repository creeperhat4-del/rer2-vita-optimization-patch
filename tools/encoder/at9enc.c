// at9enc.c: own ATRAC9 encoder (mono / stereo), written from the open decoder LibAtrac9 (MIT, Alex Barney); uses its tables and code books.
// at9enc <in: raw s16le> <out.at9> <rate 12000|24000|48000> <channels 1|2> <frame bytes> <samples> [loop start, loop end]
// 28 Dec 2026: bit split only as Sony's own files have it (167,908 frames looked at, dlgstat.py): always gradient mode 3, start unit 8 to 15, no fine part; silence as 3 bands, start unit 9, value 0, boundary 10.
// 29 Dec 2026: bytes left over are 01 (were 00), silent frames inside a line have 3 bands.
// Before, all four modes were used and silence was mode 0 with the same value at both ends: the Vita went silent there until the end of the line ("Claire, look!" ... , user 28 Dec), ffmpeg's decoder lost its place ("Invalid block flags").
// Method: MDCT with the format's own window; masking curve from the spectrum; for every frame the bit split (gradient mode, start, value, boundary) with the least audible noise that fits.
#include "ext/LibAtrac9/C/src/structures.h"
#include "ext/LibAtrac9/C/src/tables.h"
#include "ext/LibAtrac9/C/src/huffCodes.h"
#include "ext/LibAtrac9/C/src/bit_allocation.h"
#include "ext/LibAtrac9/C/src/decinit.h"
#include "ext/LibAtrac9/C/src/utility.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { unsigned char *b; int pos; } BW;
static void put(BW *w, unsigned v, int n) { for (int i = n - 1; i >= 0; --i, ++w->pos) if (v >> i & 1) w->b[w->pos >> 3] |= 0x80 >> (w->pos & 7); }
static Atrac9Handle H; static int N, P, h2;                       // frame samples, power
static double g_scale;
static void dct4(const double *in, double *out) {                 // same transform as the decoder's (its own inverse up to a factor)
    static double *T; static int n0;
    if (n0 != N) { free(T); T = malloc(sizeof(double) * N * N); n0 = N; for (int k = 0; k < N; ++k) for (int n = 0; n < N; ++n) T[k * N + n] = cos(M_PI / N * (n + 0.5) * (k + 0.5)); }
    for (int k = 0; k < N; ++k) { double s = 0; const double *t = T + k * N; for (int n = 0; n < N; ++n) s += t[n] * in[n]; out[k] = s; }
}
static void mdct(const double *x, double *X) {                    // x: 2N samples
    const double *v = MdctWindow[P - 6]; double d[256];
    for (int m = 0; m < h2; ++m) {
        d[h2 + m] = v[m] * x[m] - v[N - 1 - m] * x[N - 1 - m];
        d[m] = -v[h2 + m] * x[N + h2 - 1 - m] - v[h2 - 1 - m] * x[N + h2 + m];
    }
    dct4(d, X); for (int k = 0; k < N; ++k) X[k] *= g_scale;
}
typedef struct { double X[256], M[30], E[30]; int sf[31], prev[31]; int bits[30][31][2]; double noise[30][31]; } Ch; // bits/noise by unit, total precision 1..30, code book set
static Ch C[2];
static int units, bands, stereoUnits;
static int qv(double x, int sf, int p) { const double s = x / SpectrumScale[sf]; int q = (int)lrint(s * QuantizerInverseStepSize[p]); const int m = (1 << p) - 1; return q > m ? m : q < -m ? -m : q; }
static void quant(const Ch *c, int u, int pr, int *q, int *f) {   // pr: whole precision, 16.. = fine part
    const int p = pr > 15 ? 15 : pr, pf = pr > 15 ? pr - 15 : 0, a = QuantUnitToCoeffIndex[u], n = QuantUnitToCoeffCount[u];
    for (int i = 0; i < n; ++i) {
        q[i] = qv(c->X[a + i], c->sf[u], p); f[i] = 0;
        if (pf) { const double r = c->X[a + i] / SpectrumScale[c->sf[u]] - q[i] * QuantizerStepSize[p]; const int m = (1 << pf) - 1; int z = (int)lrint(r / QuantizerFineStepSize[pf]); f[i] = z > m ? m : z < -m ? -m : z; }
    }
    int any = 0; for (int i = 0; i < n; ++i) any |= q[i]; if (!any && c->sf[u] == 0) q[0] = p == 2 ? -3 : 1;   // -3: as in the silence of Sony's files
}
// a silent unit has no code word in the small code books: one value of 1 at the lowest scale (3e-5 of a step, never heard)
static int unitBits(const int *q, int u, int pr, int set, BW *w) {
    const int p = pr > 15 ? 15 : pr, n = QuantUnitToCoeffCount[u]; int t = 0;
    if (p + 1 <= MaxHuffPrecision[H.Config.HighSampleRate]) {
        const HuffmanCodebook *hc = &HuffmanSpectrum[set][p + 1][QuantUnitToCodebookIndex[u]]; const int mask = (1 << hc->ValueBits) - 1; if (!hc->Bits) return 100000;
        for (int i = 0; i < n; i += hc->ValueCount) {
            int v = 0; for (int j = hc->ValueCount - 1; j >= 0; --j) v = v << hc->ValueBits | (q[i + j] & mask);
            if (!hc->Bits[v]) return 100000;                      // no such code word
            t += hc->Bits[v]; if (w) put(w, hc->Codes[v], hc->Bits[v]);
        }
    } else { t = n * (p + 1); if (w) for (int i = 0; i < n; ++i) put(w, q[i] & ((1 << (p + 1)) - 1), p + 1); }
    return t;
}
static int cost(Ch *c, int u, int pr, int set, double *nz) {
    if (pr > 15) { *nz += 1000; return 100000; }                  // no fine part
    if (c->bits[u][pr][set] < 0) {
        int q[16], f[16]; quant(c, u, pr, q, f); const int a = QuantUnitToCoeffIndex[u], n = QuantUnitToCoeffCount[u], p = pr > 15 ? 15 : pr; double e = 0;
        for (int i = 0; i < n; ++i) { const double r = c->X[a + i] - SpectrumScale[c->sf[u]] * (q[i] * QuantizerStepSize[p] + (pr > 15 ? f[i] * QuantizerFineStepSize[pr - 15] : 0)); e += r * r; }
        c->noise[u][pr] = e; for (int s = 0; s < 2; ++s) c->bits[u][pr][s] = unitBits(q, u, pr, s, NULL) + (pr > 15 ? n * (pr - 15 + 1) : 0);
    }
    *nz += log2(1.0 + c->noise[u][pr] / c->M[u]) * (u < 8 ? 1.0 : u < 12 ? 1.3 : u < 20 ? 1.6 : 2.0); return c->bits[u][pr][set];
}
static void books(const int *sf0, int qu, int *set) {             // CalculateSpectrumCodebookIndex
    int sf[31]; memcpy(sf, sf0, sizeof(sf)); memset(set, 0, sizeof(int) * 30); if (qu <= 1 || H.Config.HighSampleRate) return;
    sf[qu] = sf[qu - 1]; int avg = 0; if (qu > 12) { for (int i = 0; i < 12; ++i) avg += sf[i]; avg = (avg + 6) / 12; }
    for (int i = 8; i < qu; ++i) { const int a = sf[i - 1], b = sf[i + 1]; if (sf[i] - Min(a, b) >= 3 || sf[i] - a + sf[i] - b >= 3) set[i] = 1; }
    for (int i = 12; i < qu; ++i) if (!set[i] && sf[i] - Min(sf[i - 1], sf[i + 1]) >= 2 && sf[i] >= avg - (QuantUnitToCoeffCount[i] == 16)) set[i] = 1;
}
// ---- scale factors: every way of writing them, the shortest wins
static int sfUns(const int *v, int n, int L, BW *w, int first) {  // chain of differences with the unsigned book of L bits; -1 if a value does not fit
    const HuffmanCodebook *hc = &HuffmanScaleFactorsUnsigned[L]; int t = L;
    for (int i = 0; i < n; ++i) if (v[i] < 0 || v[i] >= 1 << L) return -1;
    if (w) put(w, v[0], L);
    for (int i = 1; i < n; ++i) { const int d = (v[i] - v[i - 1]) & ((1 << L) - 1); if (!hc->Bits[d]) return -1; t += hc->Bits[d]; if (w) put(w, hc->Codes[d], hc->Bits[d]); }
    return t;
}
static int sfSig(const int *sf, const int *base, int n, int nb, int L, BW *w) {
    const HuffmanCodebook *hc = &HuffmanScaleFactorsSigned[L]; int t = 0; const int m = Min(n, nb);
    for (int i = 0; i < m; ++i) {
        int d = sf[i] - base[i]; if (L == 5) d = SignExtend32(d & 31, 5);
        if (d < -(1 << (L - 1)) || d >= 1 << (L - 1)) return -1;
        const int k = d & ((1 << L) - 1); if (!hc->Bits[k]) return -1; t += hc->Bits[k]; if (w) put(w, hc->Codes[k], hc->Bits[k]);
    }
    for (int i = m; i < n; ++i) { t += 5; if (w) put(w, sf[i], 5); }
    return t;
}
static int writeSf(int ch, int first, int nprev, BW *w) {
    const int *sf = C[ch].sf, *prev = C[ch].prev; const int n = units; int best = 1 << 30, bm = 0, ba = 0, bb = 0, bl = 0, v[31];
    for (int g = 0; g < 8; ++g) { int lo = 99, hi = -99; for (int i = 0; i < n; ++i) { v[i] = sf[i] + ScaleFactorWeights[g][i]; lo = Min(lo, v[i]); hi = Max(hi, v[i]); }
        if (lo > 31) lo = 31;
        for (int L = 3; L <= 6; ++L) { int z[31]; if (hi - lo >= 1 << L) continue; for (int i = 0; i < n; ++i) z[i] = v[i] - lo; const int t = sfUns(z, n, L, NULL, 0); if (t >= 0 && t + 10 < best) { best = t + 10; bm = 0; ba = g; bb = lo; bl = L; } } }
    if (ch == 0) { int lo = 99, hi = 0; for (int i = 0; i < n; ++i) { lo = Min(lo, sf[i]); hi = Max(hi, sf[i]); }
        for (int L = 2; L <= 5; ++L) { const int b = L < 5 ? lo : 0; if (hi - b >= 1 << L) continue; const int t = 2 + (L < 5 ? 5 : 0) + n * L; if (t < best) { best = t; bm = 1; bb = b; bl = L; } } }
    for (int k = 0; k < (ch ? 2 : 1); ++k) {                      // against a base: the frame before, or channel 0
        const int own = ch == 0 || k == 1; if (own && first) continue;
        const int *base = own ? prev : C[0].sf; const int nb = own ? nprev : units;
        for (int L = 2; L <= 5; ++L) { const int t = sfSig(sf, base, n, nb, L, NULL); if (t >= 0 && t + 2 < best) { best = t + 2; bm = ch == 0 ? 2 : own ? 3 : 1; bl = L; } }
        if (ch && own) continue;                                  // difference chain on a base: channel 0 mode 3 (frame before), channel 1 mode 2 (channel 0)
        const int m = Min(n, nb); int lo = 99, hi = -99; if (!m) continue; for (int i = 0; i < m; ++i) { v[i] = sf[i] - base[i]; lo = Min(lo, v[i]); hi = Max(hi, v[i]); }
        if (lo < -16) continue; if (lo > 15) lo = 15;
        for (int L = 1; L <= 4; ++L) { if (hi - lo >= 1 << L) continue; int z[31]; for (int i = 0; i < m; ++i) z[i] = v[i] - lo; int t = sfUns(z, m, L, NULL, 0); if (t >= 0 && (t += 7 + 5 * (n - m)) < best) { best = t; bm = ch == 0 ? 3 : 2; bb = lo; bl = L; } }
    }
    if (!w) return best + 2;
    put(w, bm, 2); const int vlc = bm == 0, clc = ch == 0 && bm == 1, dist = (ch == 0 && bm == 2) || (ch && (bm == 1 || bm == 3));
    if (vlc) { int z[31]; put(w, ba, 3); put(w, bb, 5); put(w, bl - 3, 2); for (int i = 0; i < n; ++i) z[i] = sf[i] + ScaleFactorWeights[ba][i] - bb; sfUns(z, n, bl, w, 0); }
    else if (clc) { put(w, bl - 2, 2); if (bl < 5) put(w, bb, 5); for (int i = 0; i < n; ++i) put(w, sf[i] - bb, bl); }
    else if (dist) { const int own = ch == 0 || bm == 3; put(w, bl - 2, 2); sfSig(sf, own ? prev : C[0].sf, n, own ? nprev : units, bl, w); }
    else { const int *base = ch == 0 ? prev : C[0].sf; const int m = Min(n, ch == 0 ? nprev : units); int z[31]; put(w, bb + 16, 5); put(w, bl - 1, 2); for (int i = 0; i < m; ++i) z[i] = sf[i] - base[i] - bb; sfUns(z, m, bl, w, 0); for (int i = m; i < n; ++i) put(w, sf[i], 5); }
    return best + 2;
}
static Block B;                                                   // only the fields CreateGradient / CalculateMask / CalculatePrecisions read
static int alloc(int chn, int mode, int su, int eu, int sv, int ev, int bound, int set[2][30], double *nz) {
    B.QuantizationUnitCount = units; B.GradientMode = mode; B.GradientStartUnit = su; B.GradientEndUnit = eu; B.GradientStartValue = sv; B.GradientEndValue = ev; B.GradientBoundary = bound;
    CreateGradient(&B); int t = 0; *nz = 0;
    for (int c = 0; c < chn; ++c) { B.Channels[c].Block = &B; memcpy(B.Channels[c].ScaleFactors, C[c].sf, sizeof(C[c].sf)); CalculateMask(&B.Channels[c]); CalculatePrecisions(&B.Channels[c]);
        for (int u = 0; u < units; ++u) t += cost(&C[c], u, B.Channels[c].Precisions[u] + B.Channels[c].PrecisionsFine[u], set[c][u], nz); }
    return t;
}
static double g_f2b[30], g_abs[30];
static void analyse(Ch *c) {                                      // scale factors and masking level of every unit
    double e[30], s[30];
    for (int u = 0; u < units; ++u) {
        double m = 0; e[u] = 0; for (int i = QuantUnitToCoeffIndex[u]; i < QuantUnitToCoeffIndex[u + 1]; ++i) { m = fmax(m, fabs(c->X[i])); e[u] += c->X[i] * c->X[i]; }
        int k = 0; while (k < 31 && m > SpectrumScale[k]) ++k; c->sf[u] = k;
    }
    for (int u = 0; u < units; ++u) { s[u] = 0; for (int v = 0; v < units; ++v) { const double d = g_f2b[u] - g_f2b[v]; s[u] += e[v] * pow(10, -(d >= 0 ? 1.2 * d : -2.7 * d)); } }
    for (int u = 0; u < units; ++u) c->M[u] = fmax(s[u] * pow(10, -1.5), g_abs[u] * QuantUnitToCoeffCount[u]);
    for (int u = 0; u < 30; ++u) for (int p = 0; p < 31; ++p) c->bits[u][p][0] = c->bits[u][p][1] = -1;
}
int main(int argc, char **argv) {
    if (argc < 7) return 2;
    const int rate = atoi(argv[3]), chn = atoi(argv[4]), fb = atoi(argv[5]), total = atoi(argv[6]), ls = argc > 8 ? atoi(argv[7]) : -1, le = argc > 8 ? atoi(argv[8]) : -1;
    const int ri = rate == 12000 ? 1 : rate == 24000 ? 4 : 7, si = 2, fps = 1 << si;
    unsigned char cfg[4] = { 0xFE, (unsigned char)(ri << 4 | (chn == 2 ? 2 : 0) << 1), (unsigned char)((fb - 1) >> 3), (unsigned char)(((fb - 1) & 7) << 5 | si << 3) };
    if (InitDecoder(&H, cfg, 16)) { fprintf(stderr, "bad config\n"); return 2; }
    N = H.Config.FrameSamples; P = H.Config.FrameSamplesPower; h2 = N / 2; g_scale = 0;
    { FILE *f = fopen(argv[1], "rb"); if (!f) return 2; fclose(f); }
    // factor: transform there and back must give 1. dct4 twice = N/2; the decoder's transform is dct4 (checked by the round trip below in the test)
    g_scale = 2.0 / N;
    bands = MaxBandCount[ri];
    const double kbps = fb * 8.0 * rate / N / 1000 / chn;          // few bits: leave out the very top
    bands = rate == 48000 ? (kbps < 56 ? 8 : kbps < 68 ? 10 : kbps < 80 ? 12 : kbps < 100 ? 13 : 15) : rate == 24000 ? (kbps < 40 ? 8 : kbps < 46 ? 10 : 12) : 8;
    if (getenv("AT9_BANDS")) bands = atoi(getenv("AT9_BANDS"));
    units = BandToQuantUnitCount[bands]; stereoUnits = units;
    for (int u = 0; u < 30; ++u) { const double f = (QuantUnitToCoeffIndex[u] + QuantUnitToCoeffIndex[u + 1]) / 2.0 * rate / 2 / N, k = f / 1000 + 0.02; g_f2b[u] = 13 * atan(0.00076 * f) + 3.5 * atan(f / 7500 * f / 7500);
        const double db = 3.64 * pow(k, -0.8) - 6.5 * exp(-0.6 * (k - 3.3) * (k - 3.3)) + 1e-3 * pow(k, 4); g_abs[u] = pow(10, (fmin(db, 60) - 6) / 10); }
    const int sfBytes = fb * fps, sfn = (total + N + N * fps - 1) / (N * fps); unsigned char *out = calloc(sfBytes + 512, 1);
    short *in = calloc((size_t)(sfn * fps + 3) * N, 2 * chn); FILE *f = fopen(argv[1], "rb"); if (fread(in + N * chn, 2 * chn, total, f) != (size_t)total) { fprintf(stderr, "short input\n"); return 2; } fclose(f);
    FILE *o = fopen(argv[2], "wb"); const int data = sfn * sfBytes, sm = ls >= 0 ? 68 : 0;
    unsigned h[64] = { 0 }; int k = 0; unsigned short *q;
    h[k++] = 0x46464952; h[k++] = 4 + 60 + 20 + sm + 8 + data; h[k++] = 0x45564157; h[k++] = 0x20746d66; h[k++] = 52; q = (unsigned short *)&h[k]; q[0] = 0xFFFE; q[1] = chn; k++;
    h[k++] = rate; h[k++] = (unsigned)((double)sfBytes * rate / (N * fps) + 0.5); q = (unsigned short *)&h[k]; q[0] = sfBytes; q[1] = 0; k++; q = (unsigned short *)&h[k]; q[0] = 34; q[1] = N * fps; k++; h[k++] = chn == 2 ? 3 : 4;
    h[k++] = 0x47E142D2; h[k++] = 0x4D8D36BA; h[k++] = 0x4F6561FC; h[k++] = 0x6C838C1F ; k -= 4; memcpy(&h[k], "\xd2\x42\xe1\x47\xba\x36\x8d\x4d\x88\xfc\x61\x65\x4f\x8c\x83\x6c", 16); k += 4; h[k++] = 1; memcpy(&h[k++], cfg, 4); h[k++] = 0;
    h[k++] = 0x74636166; h[k++] = 12; h[k++] = total; h[k++] = N; h[k++] = N;
    if (sm) { h[k++] = 0x6c706d73; h[k++] = 60; h[k++] = 0; h[k++] = 0; h[k++] = 1000000000 / rate; h[k++] = 60; h[k++] = 0; h[k++] = 0; h[k++] = 0; h[k++] = 1; h[k++] = 24; h[k++] = 0; h[k++] = 0; h[k++] = ls; h[k++] = le; h[k++] = 0; h[k++] = 0; }
    h[k++] = 0x61746164; h[k++] = data; fwrite(h, 4, k, o);
    int fr = 0; double sumnz = 0;
    for (int s = 0; s < sfn; ++s) {
        int tb = bands, quiet = 1; const int fr0 = fr;
        for (size_t n = (size_t)fr * N * chn; n < ((size_t)(fr + fps) + 1) * N * chn && quiet; ++n) if (in[n]) quiet = 0;
        if (quiet) tb = 3;
                        // a superframe that does not fit is written again with a band less
        again: units = BandToQuantUnitCount[tb]; fr = fr0;
        BW w = { out, 0 }; memset(out, 0, sfBytes + 512); int nprev = 0, pb = tb;
        for (int i = 0; i < fps; ++i, ++fr) {
            double x[512]; const int first = i == 0; int set[2][30], fbn = tb, none = 1; units = BandToQuantUnitCount[tb];
            for (int c = 0; c < chn; ++c) {
                memcpy(C[c].prev, C[c].sf, sizeof(C[c].sf));
                for (int n = 0; n < 2 * N; ++n) x[n] = in[((size_t)fr * N + n) * chn + c];
                mdct(x, C[c].X); analyse(&C[c]); for (int u = 0; u < units; ++u) none &= !C[c].sf[u];
            }
            if (none) { fbn = 3; units = BandToQuantUnitCount[3]; }   // a silent frame inside a line: few bands, as in Sony's files (never a silent frame with 16 units or more there)
            for (int c = 0; c < chn; ++c) books(C[c].sf, units, set[c]);
            const int par = first || fbn != pb; pb = fbn;
            const int left = sfBytes - w.pos / 8, avail = (i == fps - 1 ? left : Min(left - (fps - 1 - i) * (fb - fb / 10), fb + fb / 4 + (left - (fps - i) * fb))) * 8;
            int side = 2 + (par ? 5 + (chn == 2 ? 4 : 0) : 0) + 1 + (chn == 2 ? 2 : 0); for (int c = 0; c < chn; ++c) side += writeSf(c, first, nprev, NULL);
            int bM = -1, bS = 0, bE = 0, bV = 0, bW = 0, bB = 0; double best = 1e300;
            const int m = 3, ev = 0; for (int su = 8; su <= 15; ++su) {
                // m > 0: value from sv at unit su to 31 at unit 31; m = 0: sv .. sv + slope over all units
                const int room = avail - side - (m ? 2 + 10 + 4 : 2 + 12 + 10 + 4); int lo = 0, hi = 32; double nz;
                #define A(sv, b) alloc(chn, m, su, m ? 31 : units, sv, m ? 31 : Min(31, sv + ev), b, set, &nz)
                while (lo < hi) { const int sv = (lo + hi) >> 1; if (A(sv, 0) <= room) hi = sv; else lo = sv + 1; }
                if (lo > 31) continue;
                int b0 = 0, b1 = Min(15, units); while (b0 < b1) { const int b = (b0 + b1 + 1) >> 1; if (A(lo, b) <= room) b0 = b; else b1 = b - 1; }
                A(lo, b0); if (nz < best) { best = nz; bM = m; bS = su; bE = m ? 31 : units; bV = lo; bW = m ? 31 : Min(31, lo + ev); bB = b0; }
            }
            if (bM < 0) { if (tb <= 3) { fprintf(stderr, "frame %d does not fit\n", fr); return 3; } --tb; goto again; }
            sumnz += best;
            put(&w, !first, 1); put(&w, !par, 1);                // first in the superframe / band parameters as before
            if (par) { put(&w, fbn - 3, 4); if (chn == 2) put(&w, fbn - 3, 4); put(&w, 0, 1); }
            put(&w, bM, 2); if (bM) { put(&w, bS, 5); put(&w, bV, 5); } else { put(&w, bS, 6); put(&w, bE - 1, 6); put(&w, bV, 5); put(&w, bW, 5); } put(&w, bB, 4);
            if (chn == 2) { put(&w, 0, 1); put(&w, 0, 1); }
            put(&w, 0, 1);                                         // no extension data
            double nz; alloc(chn, bM, bS, bE, bV, bW, bB, set, &nz);
            for (int c = 0; c < chn; ++c) {
                writeSf(c, first, nprev, &w); int qs[30][16], fs[30][16];
                for (int u = 0; u < units; ++u) { const int pr = B.Channels[c].Precisions[u] + B.Channels[c].PrecisionsFine[u]; quant(&C[c], u, pr, qs[u], fs[u]); unitBits(qs[u], u, pr, set[c][u], &w); }
                for (int u = 0; u < units; ++u) if (B.Channels[c].PrecisionsFine[u]) for (int j = 0; j < QuantUnitToCoeffCount[u]; ++j) put(&w, fs[u][j] & ((2 << B.Channels[c].PrecisionsFine[u]) - 1), B.Channels[c].PrecisionsFine[u] + 1);
            }
            w.pos = (w.pos + 7) & ~7; nprev = units;
            if (w.pos > sfBytes * 8) { fprintf(stderr, "frame %d: %d of %d bytes\n", fr, w.pos / 8, sfBytes); return 3; }
        }
        for (int z = w.pos / 8; z < sfBytes; ++z) out[z] = 1;       // Sony fills what is left with 01, never with 00 (29 Dec 2026)
        fwrite(out, 1, sfBytes, o);
    }
    fclose(o); if (getenv("AT9_V")) fprintf(stderr, "%d frames, audible noise %.2f a frame\n", fr, sumnz / fr);
    return 0;
}
