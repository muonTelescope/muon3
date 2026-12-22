// Tests of src/core.c on a computer:  cc -O2 -Wall -Wextra -DSETTLE_MS=30000u -Isrc test/test_core.c src/core.c -lm -o /tmp/t && /tmp/t [packet file]
#include "core.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int bad, n;
#define OK(...) do { n++; if (!(__VA_ARGS__)) { bad++; printf("FAIL line %d: %s\n", __LINE__, #__VA_ARGS__); } } while (0)
#define NEAR(a, b, e) do { n++; double x_ = (a), y_ = (b); if (!(fabs(x_ - y_) <= (e))) { bad++; printf("FAIL line %d: %s = %g, expected %g\n", __LINE__, #a, x_, y_); } } while (0)
static double rnd(void) { return (rand() + .5) / (RAND_MAX + 1.); }
static double poisson(double m) { if (m > 50) return floor(m + sqrt(m) * sqrt(-2 * log(rnd())) * cos(6.2831853 * rnd()) + .5); double l = exp(-m), p = 1; int k = 0; while ((p *= rnd()) > l) k++; return k; }

// The board: averaged supply with a 0.05 s lag. fault 1: divider open, 2: driver stuck at the 91 V limit, 3: supply dead
static float plant(float *hv, const bias_t *b, int fault, float gain, float dt) {
    float to = fault == 3 ? 4 : fault == 2 ? 91.3f : bias_enabled(b) ? hv_from_duty(b->duty) * gain : 4; *hv += (to - *hv) * (1 - expf(-dt / .05f)); return fault == 1 ? 0 : *hv;
}
int main(int argc, char **argv) {
    // ---- board arithmetic, against the resistor network worked out node by node
    for (float d = 0; d <= .45f; d += .05f) { double vr = 1.5, vth = (vr / 1e3 + d * 3.3 / 10.1e3) / (1 / 1e3 + 1 / 10.1e3); NEAR(thr_duty((vr - vth) * 1e3 / 4.89, 4.89f), d, 1e-4); }
    NEAR(hv_from_duty(hv_to_duty(68)), 68, .01); NEAR(hv_from_duty(0), 83.67, .05); NEAR(hv_from_duty(1), 53.07, .05); NEAR(hv_from_adc(4095 * (68 * 75 / 2075.) / 3.3, 1), 68, .01);
    NEAR(ntc_celsius(2047.5), 25, .01); { double r = 10e3 * exp(3950 * (1 / 283.15 - 1 / 298.15)); NEAR(ntc_celsius(4095 * r / (r + 10e3)), 10, .05); } OK(isnan(ntc_celsius(4095))); OK(isnan(ntc_celsius(0)));
    { double ic = (3.3 * trim_duty(3, .62f) - .62) / 22e3; NEAR(ic * 47e3, 3, .01); } OK(trim_duty(0, .62f) == 0);

    // ---- settings
    config_t c; config_default(&c); OK(config_ok(&c)); c.thr_pe[1] = 12; OK(!config_ok(&c)); config_seal(&c); OK(config_ok(&c)); c.vop25[0] = 95; config_seal(&c); OK(!config_ok(&c)); c.vop25[0] = NAN; config_seal(&c); OK(!config_ok(&c));
    config_default(&c); float t25[3] = {25, 25, 25}; OK(!bias_plan(&c, t25).ok);

    // ---- bias plan
    c.vop25[0] = 68; c.vop25[1] = 69.5f; c.vop25[2] = 66; bias_plan_t p = bias_plan(&c, t25); OK(p.ok && !p.warn); NEAR(p.hv, 71, 1e-3); NEAR(p.drop[0], 1.5, 1e-3); NEAR(p.drop[1], 0, 1e-3); NEAR(p.drop[2], 3.5, 1e-3);
    float t35[3] = {35, 35, 35}; NEAR(bias_plan(&c, t35).hv, 71.6, 1e-3); float tn[3] = {NAN, 35, NAN}; p = bias_plan(&c, tn); OK(p.warn & WARN_TEMP); NEAR(p.hv, 71.6, 1e-3); NEAR(p.drop[0], 1.5, 1e-3);
    c.vop25[2] = 62; p = bias_plan(&c, t25); OK((p.warn & WARN_TRIM) && !p.ok); c.vop25[2] = 63.8f; p = bias_plan(&c, t25); OK((p.warn & WARN_TRIM) && p.ok); c.vop25[2] = 66;
    for (int i = 0; i < NCH; i++) { p = bias_plan(&c, t25); NEAR(p.hv - p.drop[i] - 1.5f, c.vop25[i], 1e-3); }                          // what each sensor gets, its other side being at 1.5 V
    {   // a missing tile: needs no voltage, does not set the supply, does not warn about its open thermistor
        config_t a = c; float t[3] = {25, NAN, 25}; a.vop25[1] = 0; p = bias_plan(&a, t); OK(!p.ok); a.absent = 2; config_seal(&a); OK(config_ok(&a)); p = bias_plan(&a, t); OK(p.ok && p.warn == WARN_ABSENT0 << 1); NEAR(p.hv, 69.5, 1e-3); NEAR(p.drop[0], 0, 1e-3); NEAR(p.drop[2], 2, 1e-3);
        a.absent = 7; config_seal(&a); OK(!config_ok(&a)); OK(c.absent == 0 && sizeof(config_t) == 112);                                    // settings stored by version 0.2 stay valid
    }

    // ---- bias control: gain error of the board, temperature steps, faults
    for (int k = 0; k < 3; k++) {
        bias_t b; bias_init(&b); bias_request(&b, true); float hv = 4, top = 0, g = (float[]){1, .97f, 1.03f}[k]; int on = -1;
        for (int i = 0; i < 3000; i++) { p = bias_plan(&c, i < 1500 ? t25 : t35); bias_step(&b, &p, plant(&hv, &b, 0, g, .1f), 100); if (hv > top) top = hv; if (b.state == BIAS_ON && on < 0) on = i; if (i == 1499) NEAR(hv, 71, .1); }
        OK(on > 300 && on < 800); OK(b.state == BIAS_ON); NEAR(hv, 71.6, .1); OK(top < 72.6f);
        bias_request(&b, false); OK(!bias_enabled(&b) && b.duty == 1);
    }
    for (int f = 1; f <= 3; f++) {                                              // the fault appears after two minutes of normal running
        bias_t b; bias_init(&b); bias_request(&b, true); float hv = 4, top = 0; int off = -1; p = bias_plan(&c, t25);
        for (int i = 0; i < 16000; i++) { bias_step(&b, &p, plant(&hv, &b, i > 1200 ? f : 0, 1, .1f), 100); if (i > 1200 && f != 2 && hv > top) top = hv; if (b.state == BIAS_FAULT && off < 0) off = i - 1200; }
        printf("fault %s: off after %.1f s, highest %.1f V, %d retries\n", FAULT_NAME[b.fault], off / 10., top, b.retries); OK(off > 0 && off < 90); OK(b.fault == (bias_fault_t[]){0, FAULT_SENSE, FAULT_HIGH, FAULT_LOW}[f] || (f == 3 && b.fault == FAULT_SENSE)); OK(top < 72); OK(b.state == BIAS_FAULT); OK(b.retries == 3);
    }

    // ---- counts, packet, table row, flash record
    minute_t m = {.sequence = 4000000000u, .interval_ms = 60000, .uptime_ms = 120000, .epoch = 1798000000, .physics = true, .env_ok = true, .hv_settled = true, .hv = 69.5f, .tile_c = {21.5f, NAN, -3.25f}, .thr_pe = {10, 10, 10}, .drop = {1.5f, 0, 3.5f}, .pressure_pa = 98286, .air_c = -12.345f, .humidity = 40.5f, .tilt_deg = 1.2f, .lux = 0.25f, .width_ns = {412, NAN, 388}, .baro = BARO_BMP581};
    for (int i = 0; i < 8; i++) m.pattern[i] = 100 + i; for (int i = 0; i < 3; i++) m.edges[i] = 70000 + i;
    derive(m.pattern, m.count); OK(m.count[C01] == 103 + 107 && m.count[C02] == 105 + 107 && m.count[C12] == 106 + 107 && m.count[C012] == 107 && m.count[S0] == 101 + 103 + 105 + 107);
    totals_t t = {.boot_id = 0xFEDCBA9876543210ull, .device_id = {1, 2, 3, 4, 5, 6}}; totals_add(&t, &m); totals_add(&t, &m); m.physics = false; totals_add(&t, &m); m.physics = true; OK(t.total[C01] == 420 && t.exposure_ms == 120000);
    uint8_t pk[PACKET_SIZE]; live_t w = {.flags = 127, .hv = 70, .status = 7, .uptime_ms = 120010}; packet_encode(pk, &t, &m, &w); if (argc > 1) { FILE *f = fopen(argv[1], "wb"); fwrite(pk, 1, sizeof pk, f); fclose(f); }
    uint8_t r[REC_SIZE]; uint32_t idx; uint64_t boot; minute_t q; rec_pack(r, 77, t.boot_id, &m); OK(rec_unpack(r, &idx, &boot, &q) && idx == 77 && boot == t.boot_id && q.sequence == m.sequence && q.epoch == m.epoch && !memcmp(q.count, m.count, sizeof m.count) && !memcmp(q.edges, m.edges, sizeof m.edges));
    NEAR(q.hv, 69.5, .01); OK(isnan(q.tile_c[1])); NEAR(q.tile_c[2], -3.25, .01); NEAR(q.pressure_pa, 98286, .1); NEAR(q.air_c, -12.345, .01); NEAR(q.lux, .25, 1e-6); NEAR(q.width_ns[0], 412, 1); OK(isnan(q.width_ns[1])); OK(q.baro == BARO_BMP581);
    uint16_t wh[WIDTH_BINS] = {0}; OK(isnan(width_median(wh))); for (int i = 0; i < 100; i++) wh[10 + i % 11]++; NEAR(width_median(wh), 15.5 * 16, 9); wh[255] = 40; NEAR(width_median(wh), 17.7 * 16, 9);
    char a[700], b2[700]; int la = csv_row(a, sizeof a, t.device_id, boot, &m, "lab"), lb = csv_row(b2, sizeof b2, t.device_id, boot, &q, "lab"); OK(la > 0 && lb > 0); int ca = 0, ch = 0; for (char *s = a; *s; s++) ca += *s == ','; for (const char *s = CSV_HEADER; *s; s++) ch += *s == ','; OK(ca == ch); printf("%d columns; row: %s", ca + 1, b2);
    for (int i = 0; i < 128; i++) { r[i] ^= 1; OK(!rec_unpack(r, &idx, NULL, NULL)); r[i] ^= 1; }
    char iso[24]; iso_utc(iso, sizeof iso, 1798000000); OK(!strcmp(iso, "2026-12-23T04:26:40Z")); iso_utc(iso, sizeof iso, 1709208000); OK(!strcmp(iso, "2024-02-29T12:00:00Z"));

    // ---- flash log with power cuts: a small ring of 5 sectors, 3000 appends, each write or erase may be cut short
    enum { SEC = 5, CAP = SEC * 32 }; static uint8_t fl[CAP * REC_SIZE]; memset(fl, 0xFF, sizeof fl); uint32_t next = 0, cuts = 0, lost = 0; static uint8_t good[4000]; memset(good, 0, sizeof good);
    for (int k = 0; k < 3000; k++) {
        uint32_t s = next % CAP; bool cut = rnd() < .05;
        if (s % 32 == 0) { for (uint32_t i = 0; i < 32; i++) if (next + i >= CAP) good[next + i - CAP] = 0; memset(fl + s * REC_SIZE, 0xFF, 32 * REC_SIZE); }
        rec_pack(r, next, 1, &m); int bytes = cut ? (int)(rnd() * 128) : 128; memcpy(fl + s * REC_SIZE, r, bytes); if (bytes == 128) good[next] = 1;
        if (cut) { cuts++; next = log_next(fl, SEC); } else next++;
        if (k % 37 == 0) OK(log_next(fl, SEC) == next);
        if (next >= 3990) break;
    }
    uint32_t first = log_oldest(next, SEC), found = 0; for (uint32_t i = first; i < next; i++) { bool g = rec_unpack(fl + i % CAP * REC_SIZE, &idx, NULL, NULL) && idx == i; if (g) found++; if (good[i] && !g) lost++; }
    printf("log: %u power cuts, %u records kept, %u good ones lost\n", cuts, found, lost); OK(lost == 0); OK(next - first >= CAP - 32 && next - first <= CAP);

    // ---- calibration: dark-count staircase with noise, crosstalk 20 %, 0.5 mV electronic noise, 40 ms per point as in the firmware
    for (int o = -8; o <= 8; o++) for (int k = 0; k < 6; k++) {                    // every step size with the whole staircase shifted by up to 8 mV
        float mv[140], hz[140], pe = 4.2f + .3f * k, rate = k % 2 ? 3e5f : 1e6f; int m_ = 0;
        for (float x = 2; x <= 40 && m_ < 140; x += .35f, m_++) { double h = 0; for (int j = 1; j < 12; j++) h += rate * pow(.2, j - 1) * .8 * .5 * erfc((x - o - j * pe) / .5 / sqrt(2)); double cnt = poisson(h * .04); mv[m_] = x; hz[m_] = cnt < 25 ? 0 : cnt / .04; }
        float g = staircase_mv_pe(mv, hz, m_); if (o == 0 || fabsf(g - pe) > .17f) printf("staircase, shift %d: true %.2f, found %.2f mV per p.e.\n", o, pe, g); NEAR(g, pe, abs(o) <= 6 ? .17f : .3f);
    }
    { float mv[60], hz[60]; for (int i = 0; i < 60; i++) mv[i] = 2 + .35f * i, hz[i] = 1e5f * expf(-mv[i] / 4); OK(staircase_mv_pe(mv, hz, 60) == 0); }
    for (float o = -25; o <= 25; o += 2.5f) { bisect_t q = {-45, 45}; for (int i = 0; i < 8; i++) bisect_step(&q, bisect_mid(&q) < o); NEAR(bisect_mid(&q), o, .2); }        // comparator offset        // a smooth curve has no steps
    { float mv[4] = {30, 35, 40, 45}, h[4] = {100, 90, 10, 0}; NEAR(half_height_mv(mv, h, 4, 100), 37.5, .01); }

    // ---- commands
    double v; char s[20]; const char *j = "{\"id\":3, \"op\":\"set\",\"key\":\"label\",\"value\":\"id\",\"x\":-1.5}"; OK(json_num(j, "id", &v) && v == 3); OK(json_num(j, "x", &v) && v == -1.5); OK(json_str(j, "value", s, sizeof s) && !strcmp(s, "id")); OK(!json_num(j, "op", &v)); OK(!json_num(j, "none", &v)); OK(!json_num("{\"a\":\"b", "a", &v)); OK(!json_str("{\"op\"", "op", s, 20));
    char l[] = " Lab, room 3\"x "; label_clean(l + 1); OK(!strcmp(l + 1, "Lab_room_3x_")); OK(crc32("123456789", 9) == 0xCBF43926u);
    printf("%d checks, %d failed\n", n, bad); return bad != 0;
}
