#include "core.h"
#include <math.h>
#include <stdio.h>
#include <string.h>

uint32_t crc32(const void *p, size_t n) {
    uint32_t c = ~0u; const uint8_t *b = p;
    while (n--) { c ^= *b++; for (int k = 0; k < 8; k++) c = c >> 1 ^ (0xEDB88320u & -(c & 1)); }
    return ~c;
}
void config_default(config_t *c) {
    memset(c, 0, sizeof *c); c->magic = CFG_MAGIC; c->version = CFG_VERSION; c->tc_v_per_c = .060f; c->hv_cal = 1; strcpy(c->label, "station");
    for (int i = 0; i < NCH; i++) c->mv_pe[i] = 4.89f, c->thr_pe[i] = 10, c->trim_vbe[i] = .62f;
    config_seal(c);
}
void config_seal(config_t *c) { c->crc = crc32(c, offsetof(config_t, crc)); }
static bool in(float v, float a, float b) { return v >= a && v <= b; }          // false for NAN
bool config_ok(const config_t *c) {
    if (c->magic != CFG_MAGIC || c->version != CFG_VERSION || c->crc != crc32(c, offsetof(config_t, crc))) return false;
    if (!in(c->tc_v_per_c, 0, .2f) || !in(c->hv_cal, .9f, 1.1f) || memchr(c->label, 0, sizeof c->label) == NULL || c->absent >= (1 << NCH) - 1) return false;
    for (int i = 0; i < NCH; i++)
        if (!(c->vop25[i] == 0 || in(c->vop25[i], 50, HV_MAX_V)) || !in(c->mv_pe[i], 1, 20) || !in(c->thr_pe[i], 0, 60) || !in(c->trim_vbe[i], .4f, .8f)) return false;
    return true;
}

static float clampf(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
#define VDD 3.3f
#define VREF (VDD * 10 / 22)                                                    // 12k over 10k
// VTH = VREF - (VREF - Vpwm) x 1k / 11.1k
float thr_duty(float pe, float mv_pe) { return clampf((VREF - pe * mv_pe * 1e-3f * 11.1f) / VDD, 0, 1); }
#define HV0 (1.25f + 1.02e6f * (1.25f / 18e3f + 1.25f / 110e3f))
#define HV1 (1.02e6f * VDD / 110e3f)
float hv_from_duty(float d) { return HV0 - HV1 * d; }
float hv_to_duty(float v) { return clampf((HV0 - v) / HV1, 0, 1); }
float hv_from_adc(float raw, float cal) { return raw * VDD / 4095 * (2075.f / 75) * cal; }
// drop = 47k x (Vpwm - Vbe) / 22k
float trim_duty(float drop, float vbe) { return drop < .02f ? 0 : clampf((drop * 22 / 47 + vbe) / VDD, 0, 1); }
float ntc_celsius(float raw) {                                                  // 10k B3950 to ground, 10k to the ADC reference
    if (!(raw > 60 && raw < 4000)) return NAN;
    return 1 / (1 / 298.15f + logf(raw / (4095 - raw)) / 3950) - 273.15f;
}

bias_plan_t bias_plan(const config_t *c, const float temp[NCH]) {
    bias_plan_t p = {.ok = true}; float sum = 0, want[NCH]; int n = 0;
    for (int i = 0; i < NCH; i++) { if (in(temp[i], -30, 60)) sum += temp[i], n++; else if (!(c->absent >> i & 1)) p.warn |= WARN_TEMP; }
    for (int i = 0; i < NCH; i++) {
        float t = in(temp[i], -30, 60) ? temp[i] : n ? sum / n : 25;            // the tiles of a stack are close in temperature
        if (c->absent >> i & 1) { p.warn |= WARN_ABSENT0 << i; want[i] = 0; continue; }
        if (c->vop25[i] == 0) { p.ok = false; want[i] = 0; continue; }
        want[i] = c->vop25[i] + SENSOR_V + c->tc_v_per_c * (t - 25); if (want[i] > p.hv) p.hv = want[i];
    }
    if (!p.ok) { p.hv = 0; return p; }
    float hv = clampf(p.hv, HV_MIN_V, HV_MAX_V); if (hv != p.hv) p.warn |= WARN_RANGE;
    p.hv = hv;
    for (int i = 0; i < NCH; i++) { float d = hv - want[i]; if (d > TRIM_MAX_V && !(c->absent >> i & 1)) { p.warn |= WARN_TRIM; if (d > TRIM_MAX_V + .5f) p.ok = false; } p.drop[i] = clampf(d, 0, TRIM_MAX_V); }
    return p;                                                                   // not ok: a tile would sit more than half a volt above its operating voltage
}

const char *const BIAS_NAME[] = {"off", "ramp", "settle", "on", "fault"};
const char *const FAULT_NAME[] = {"none", "too high", "too low", "no reading"};
#define RAMP_V_PER_S 3.f
#define TRACK_V_PER_S .05f
#ifndef SETTLE_MS
#define SETTLE_MS 30000u
#endif
#define RETRY_MS 300000u
#define MAX_RETRY 3
static void enter(bias_t *b, bias_state_t s) { b->state = s; b->ms_state = 0; b->ms_high = b->ms_low = b->ms_blind = 0; }
void bias_init(bias_t *b) { memset(b, 0, sizeof *b); b->duty = 1; }              // duty 1 = lowest voltage
void bias_request(bias_t *b, bool on) { b->want = on; b->retries = 0; b->fault = FAULT_NONE; if (!on || b->state == BIAS_FAULT) enter(b, BIAS_OFF); if (!on) b->duty = 1; }
static void fail(bias_t *b, bias_fault_t f) { b->fault = f; b->duty = 1; b->integ = 0; enter(b, BIAS_FAULT); }
void bias_step(bias_t *b, const bias_plan_t *p, float v, uint32_t dt) {
    float s = dt * 1e-3f; b->ms_state += dt; b->meas = v;
    if (b->state != BIAS_FAULT && (!b->want || !p->ok)) { if (b->state != BIAS_OFF) enter(b, BIAS_OFF); b->duty = 1; b->integ = 0; return; }
    if (b->state == BIAS_FAULT) {
        if (b->want && b->retries < MAX_RETRY && b->ms_state >= RETRY_MS) { b->retries++; enter(b, BIAS_OFF); }
        b->duty = 1; return;
    }
    if (b->state == BIAS_OFF) { b->set = HV_MIN_V; b->integ = 0; enter(b, BIAS_RAMP); }
    // the set point moves slowly: 3 V/s when starting, 0.05 V/s when following the temperature
    if (b->state != BIAS_RAMP && fabsf(p->hv - b->set) > 1.5f) enter(b, BIAS_RAMP);
    float step = (b->state == BIAS_RAMP ? RAMP_V_PER_S : TRACK_V_PER_S) * s; b->set += clampf(p->hv - b->set, -step, step);
    // Safety first. Reading 0 while the supply runs means the divider is broken: the supply must not be turned up blindly.
    if (v < 20 || v != v) { if ((b->ms_blind += dt) >= 3000) { fail(b, FAULT_SENSE); return; } } else b->ms_blind = 0;
    if (v > HV_MAX_V + 4) { fail(b, FAULT_HIGH); return; }
    if (v > b->set + 3 && b->ms_state > 2000) { if ((b->ms_high += dt) >= 1000) { fail(b, FAULT_HIGH); return; } } else b->ms_high = 0;
    if (v < b->set - 5 && b->ms_blind == 0) { if ((b->ms_low += dt) >= 8000) { fail(b, FAULT_LOW); return; } } else b->ms_low = 0;
    // feed-forward plus a slow correction of at most 6 V (the drop in the 10k filter, reference tolerance)
    if (b->ms_blind == 0 && b->ms_state > 500) b->integ = clampf(b->integ + .4f * s * (b->set - v), -6, 6);
    b->duty = hv_to_duty(b->set + b->integ);
    if (b->state == BIAS_RAMP && fabsf(p->hv - b->set) < .05f && fabsf(v - b->set) < .5f) enter(b, BIAS_SETTLE);
    if (b->state == BIAS_SETTLE && b->ms_state >= SETTLE_MS) { enter(b, BIAS_ON); b->retries = 0; }
}

void derive(const uint32_t n[8], uint32_t o[NCOUNT]) {
    o[C01] = n[3] + n[7]; o[C02] = n[5] + n[7]; o[C12] = n[6] + n[7]; o[C012] = n[7];
    o[S0] = n[1] + n[3] + n[5] + n[7]; o[S1] = n[2] + n[3] + n[6] + n[7]; o[S2] = n[4] + n[5] + n[6] + n[7];
}
void totals_add(totals_t *t, const minute_t *m) { if (!m->physics) return; for (int i = 0; i < NCOUNT; i++) t->total[i] += m->count[i]; t->exposure_ms += m->interval_ms; }

static void put(uint8_t *p, uint64_t v, int n) { while (n--) { *p++ = (uint8_t)v; v >>= 8; } }
void packet_encode(uint8_t o[PACKET_SIZE], const totals_t *t, const minute_t *m, const live_t *w) {
    memset(o, 0, PACKET_SIZE); o[0] = 'M'; o[1] = 'P'; o[2] = 4; o[3] = w->flags; put(o + 4, t->boot_id, 8); put(o + 12, m->sequence, 4);
    put(o + 16, m->uptime_ms, 8); put(o + 24, t->exposure_ms, 8); put(o + 32, m->epoch, 8); put(o + 40, m->interval_ms, 4);
    put(o + 44, m->env_ok ? (uint32_t)(int32_t)lroundf(m->air_c * 1000) : 0x80000000u, 4); put(o + 48, m->env_ok ? (uint32_t)lroundf(m->pressure_pa) : 0xFFFFFFFFu, 4);
    put(o + 52, w->status, 2); o[54] = w->hv;
    for (int i = 0; i < NCOUNT; i++) put(o + 56 + 8 * i, t->total[i], 8), put(o + 112 + 4 * i, m->count[i], 4);
    memcpy(o + 140, t->device_id, 6); put(o + 146, w->uptime_ms, 8);
}

// Record layout, little-endian: 0 'M3', 2 version, 3 flags, 4 index, 8 boot id, 16 uptime ms, 24 epoch s, 28 sequence, 32 interval ms, 36 patterns 8 x u32, 68 edges 3 x u32,
// 80 bias 10 mV, 82 trims mV, 88 tiles 0.01 C, 94 thresholds 0.01 p.e., 100 pressure 0.1 Pa, 104 air 0.01 C, 106 humidity 0.01 %, 108 tilt 0.01 deg, 110 warnings, 111..123 spare (0), 124 CRC-32
#define NONE16 0x8000u
static uint64_t get(const uint8_t *p, int n) { uint64_t v = 0; while (n--) v = v << 8 | p[n]; return v; }
static uint16_t fix(float v, float k) { return v != v || fabsf(v * k) > 32767 ? NONE16 : (uint16_t)(int16_t)lroundf(v * k); }
static float unfix(const uint8_t *p, float k) { uint16_t u = get(p, 2); return u == NONE16 ? NAN : (int16_t)u / k; }
void rec_pack(uint8_t o[REC_SIZE], uint32_t index, uint64_t boot, const minute_t *m) {
    memset(o, 0, REC_SIZE); o[0] = 'M'; o[1] = '3'; o[2] = 2; o[3] = m->physics | m->env_ok << 1 | m->hv_settled << 2 | m->overflow << 3;
    put(o + 4, index, 4); put(o + 8, boot, 8); put(o + 16, m->uptime_ms, 8); put(o + 24, m->epoch, 4); put(o + 28, m->sequence, 4); put(o + 32, m->interval_ms, 4);
    for (int i = 0; i < 8; i++) put(o + 36 + 4 * i, m->pattern[i], 4);
    for (int i = 0; i < NCH; i++) put(o + 68 + 4 * i, m->edges[i], 4), put(o + 82 + 2 * i, fix(m->drop[i], 1000), 2), put(o + 88 + 2 * i, fix(m->tile_c[i], 100), 2), put(o + 94 + 2 * i, fix(m->thr_pe[i], 100), 2);
    put(o + 80, fix(m->hv, 100), 2); put(o + 100, m->env_ok ? (uint32_t)lroundf(m->pressure_pa * 10) : 0, 4);
    put(o + 104, fix(m->air_c, 100), 2); put(o + 106, fix(m->humidity, 100), 2); put(o + 108, fix(m->tilt_deg, 100), 2); o[110] = m->bias_warn; o[111] = m->baro; for (int i = 0; i < NCH; i++) put(o + 112 + 2 * i, fix(m->width_ns[i], 1), 2);
    uint32_t lux; memcpy(&lux, &m->lux, 4); put(o + 120, lux, 4); put(o + 124, crc32(o, 124), 4);
}
bool rec_unpack(const uint8_t p[REC_SIZE], uint32_t *index, uint64_t *boot, minute_t *m) {
    if (p[0] != 'M' || p[1] != '3' || p[2] != 2 || get(p + 124, 4) != crc32(p, 124)) return false;
    *index = get(p + 4, 4); if (!m) return true;
    memset(m, 0, sizeof *m); *boot = get(p + 8, 8); m->physics = p[3] & 1; m->env_ok = p[3] >> 1 & 1; m->hv_settled = p[3] >> 2 & 1; m->overflow = p[3] >> 3 & 1;
    m->uptime_ms = get(p + 16, 8); m->epoch = get(p + 24, 4); m->sequence = get(p + 28, 4); m->interval_ms = get(p + 32, 4);
    for (int i = 0; i < 8; i++) m->pattern[i] = get(p + 36 + 4 * i, 4);
    for (int i = 0; i < NCH; i++) m->edges[i] = get(p + 68 + 4 * i, 4), m->drop[i] = unfix(p + 82 + 2 * i, 1000), m->tile_c[i] = unfix(p + 88 + 2 * i, 100), m->thr_pe[i] = unfix(p + 94 + 2 * i, 100);
    m->hv = unfix(p + 80, 100); m->pressure_pa = get(p + 100, 4) / 10.f; m->air_c = unfix(p + 104, 100); m->humidity = unfix(p + 106, 100); m->tilt_deg = unfix(p + 108, 100); m->bias_warn = p[110]; m->baro = p[111];
    for (int i = 0; i < NCH; i++) m->width_ns[i] = unfix(p + 112 + 2 * i, 1);
    uint32_t lux = get(p + 120, 4); memcpy(&m->lux, &lux, 4);
    derive(m->pattern, m->count); return true;
}
bool rec_blank(const uint8_t p[REC_SIZE]) { for (unsigned i = 0; i < REC_SIZE; i++) if (p[i] != 0xFF) return false; return true; }
uint32_t log_next(const uint8_t *base, uint32_t sectors) {
    uint32_t cap = sectors * REC_PER_SECTOR, best = 0, idx; bool any = false;
    for (uint32_t s = 0; s < sectors; s++)                                      // the first good record of each sector tells its age
        for (uint32_t k = 0; k < REC_PER_SECTOR; k++) {
            const uint8_t *p = base + (s * REC_PER_SECTOR + k) * REC_SIZE;
            if (rec_blank(p)) break;                                            // records are written in order: nothing after a blank one
            if (rec_unpack(p, &idx, NULL, NULL) && idx % cap == s * REC_PER_SECTOR + k) { if (!any || idx > best) best = idx, any = true; break; }
        }
    if (!any) return 0;
    for (uint32_t i = best; i / REC_PER_SECTOR == best / REC_PER_SECTOR; i++) { const uint8_t *p = base + i % cap * REC_SIZE; if (rec_blank(p)) return i; best = i; }   // damaged records are skipped, not reused
    return best + 1;
}
uint32_t log_oldest(uint32_t next, uint32_t sectors) {                          // entering a sector erases the 32 oldest records
    uint32_t cap = sectors * REC_PER_SECTOR, end = (next + REC_PER_SECTOR - 1) / REC_PER_SECTOR * REC_PER_SECTOR; return end > cap ? end - cap : 0;
}

int iso_utc(char *b, size_t n, uint64_t e) {
    uint32_t s = e % 86400; int64_t z = (int64_t)(e / 86400) + 719468, era = z / 146097; unsigned doe = z - era * 146097, yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365,
        doy = doe - (365 * yoe + yoe / 4 - yoe / 100), mp = (5 * doy + 2) / 153, d = doy - (153 * mp + 2) / 5 + 1, m = mp < 10 ? mp + 3 : mp - 9; unsigned y = yoe + era * 400 + (m <= 2);
    return snprintf(b, n, "%04u-%02u-%02uT%02u:%02u:%02uZ", y, m, d, (unsigned)(s / 3600), (unsigned)(s / 60 % 60), (unsigned)(s % 60));
}
// The first 19 columns are those of the older stations (gLowCost-iOs docs/DATA-FORMAT.md), so existing scripts read them. The rest is new.
const char CSV_HEADER[] = "epoch,iso,ch01_p13,ch02_p12,ch12_p11,ch012_p22,gpio6_p31,gpio5_p29,gpio16_p36,sequence,uptime_ms,interval_ms,physics_valid,wifi_off,hv_settled,time_set,env_valid,temp_c,pressure_hpa,"
    "schema,device_id,boot_id,firmware,label,humidity_pct,tilt_deg,hv_measured_v,trim0_v,trim1_v,trim2_v,tile0_c,tile1_c,tile2_c,thr0_pe,thr1_pe,thr2_pe,"
    "only0,only1,only01,only2,only02,only12,all012,dead_time,edges0,edges1,edges2,overflow,bias_warn,width0_ns,width1_ns,width2_ns,light_lux,barometer\n";
static int num(char *b, size_t n, float v, int dp) { return v != v ? snprintf(b, n, ",") : snprintf(b, n, ",%.*f", dp, (double)v); }
int csv_row(char *b, size_t n, const uint8_t d[6], uint64_t boot, const minute_t *m, const char *label) {
    char iso[24] = ""; size_t k = 0;
#define P(...) do { int r_ = __VA_ARGS__; if (r_ < 0 || (size_t)r_ >= n - k) return -1; k += r_; } while (0)
#define F(v, dp) P(num(b + k, n - k, v, dp))
    if (m->epoch) iso_utc(iso, sizeof iso, m->epoch);
    P(snprintf(b, n, "%llu,%s", (unsigned long long)m->epoch, iso)); for (int i = 0; i < NCOUNT; i++) P(snprintf(b + k, n - k, ",%lu", (unsigned long)m->count[i]));
    P(snprintf(b + k, n - k, ",%lu,%llu,%lu,%d,1,%d,%d,%d", (unsigned long)m->sequence, (unsigned long long)m->uptime_ms, (unsigned long)m->interval_ms, m->physics, m->hv_settled, m->epoch != 0, m->env_ok));
    F(m->env_ok ? m->air_c : NAN, 3); F(m->env_ok ? m->pressure_pa / 100 : NAN, 3);
    P(snprintf(b + k, n - k, ",100,%02X%02X%02X%02X%02X%02X,%llu,%s,%s", d[0], d[1], d[2], d[3], d[4], d[5], (unsigned long long)boot, FW_VERSION, label));
    F(m->humidity, 1); F(m->tilt_deg, 1); F(m->hv, 2); for (int i = 0; i < NCH; i++) F(m->drop[i], 2);
    for (int i = 0; i < NCH; i++) F(m->tile_c[i], 2);
    for (int i = 0; i < NCH; i++) F(m->thr_pe[i], 1);
    for (int i = 1; i < 8; i++) P(snprintf(b + k, n - k, ",%lu", (unsigned long)m->pattern[i]));
    P(snprintf(b + k, n - k, ",%lu,%lu,%lu,%lu,%d,%u", (unsigned long)m->pattern[0], (unsigned long)m->edges[0], (unsigned long)m->edges[1], (unsigned long)m->edges[2], m->overflow, m->bias_warn));
    for (int i = 0; i < NCH; i++) F(m->width_ns[i], 0);
    F(m->lux, 2); P(snprintf(b + k, n - k, ",%s\n", m->baro == BARO_BMP581 ? "BMP581" : m->baro == BARO_HP203B ? "HP203B" : ""));
    return (int)k;
}
int base64(char *o, const uint8_t *p, size_t n) {
    static const char A[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"; char *s = o;
    for (size_t i = 0; i < n; i += 3) {
        uint32_t v = p[i] << 16 | (i + 1 < n ? p[i + 1] << 8 : 0) | (i + 2 < n ? p[i + 2] : 0);
        *o++ = A[v >> 18]; *o++ = A[v >> 12 & 63]; *o++ = i + 1 < n ? A[v >> 6 & 63] : '='; *o++ = i + 2 < n ? A[v & 63] : '=';
    }
    *o = 0; return (int)(o - s);
}
static const char *find(const char *s, const char *key) {                       // value of a top-level key; skips strings, so a value cannot pose as a key
    size_t n = strlen(key); bool val = false;
    for (; *s; s++) {
        if (*s == ':') val = true; else if (*s == ',' || *s == '{') val = false;
        else if (*s == '"') {
            const char *q = ++s; while (*s && *s != '"') s += (*s == '\\' && s[1]) ? 2 : 1;
            if (!*s) return NULL;
            if (!val && (size_t)(s - q) == n && !memcmp(q, key, n)) { s++; while (*s == ' ') s++; if (*s != ':') return NULL; s++; while (*s == ' ') s++; return s; }
        }
    }
    return NULL;
}
bool json_num(const char *line, const char *key, double *v) {
    const char *s = find(line, key); if (!s) return false;
    double x = 0, f = 1; bool neg = *s == '-', any = false; s += neg;
    for (; *s >= '0' && *s <= '9'; s++) x = x * 10 + (*s - '0'), any = true;
    if (*s == '.') for (s++; *s >= '0' && *s <= '9'; s++) x += (*s - '0') * (f /= 10), any = true;
    if (!any || (*s && *s != ',' && *s != '}' && *s != ' ')) return false;
    *v = neg ? -x : x; return true;
}
bool json_str(const char *line, const char *key, char *o, size_t n) {
    const char *s = find(line, key); if (!s || *s != '"' || !n) return false;
    for (s++; *s && *s != '"'; s++) { if (*s == '\\') return false; if (n > 1) *o++ = *s, n--; }
    *o = 0; return *s == '"';
}
void label_clean(char *s) {
    char *o = s; for (; *s; s++) if ((*s >= '0' && *s <= '9') || (*s >= 'a' && *s <= 'z') || (*s >= 'A' && *s <= 'Z') || *s == '-' || *s == '_') *o++ = *s; else if (*s == ' ' && o[-1] != '_') *o++ = '_';
    *o = 0;
}

float width_median(const uint16_t h[WIDTH_BINS]) {
    uint32_t n = 0, c = 0; for (int i = 0; i < WIDTH_BINS; i++) n += h[i];
    if (n < 8) return NAN;
    for (int i = 0; i < WIDTH_BINS; i++) { if (2 * (c + h[i]) >= n) return (i + (n / 2.f - c) / h[i]) * WIDTH_BIN_NS; c += h[i]; }
    return NAN;
}
float half_height_mv(const float *mv, const float *hit, int n, float shots) {
    for (int i = 1; i < n; i++) if (hit[i - 1] >= shots / 2 && hit[i] < shots / 2) return mv[i - 1] + (mv[i] - mv[i - 1]) * (hit[i - 1] - shots / 2) / (hit[i - 1] - hit[i]);
    return 0;
}
// The rate drops at every whole photoelectron, so -d ln(rate)/d(mV) is a comb with teeth at k s + offset. Its spacing s maximises |sum w exp(2 pi i x / s)|, whatever the offset.
// Within 4 % for shifts up to 6 mV, 5 % up to 8 mV (test_core.c). Weighting the points by their counting noise was tried and is worse: too few teeth are left.
float staircase_mv_pe(const float *mv, const float *hz, int n) {
    float best = 0, bs = 0, sum = 0, mean; int m = 0;
    for (int i = 1; i < n; i++) if (hz[i] > 5 && hz[i - 1] > 5) sum += logf(hz[i - 1] / hz[i]), m++;
    if (m < 12 || sum < 1) return 0;
    mean = sum / m;
    for (float s = 3; s <= 9; s += .02f) {
        float c = 0, d = 0, a = 0;
        for (int i = 1; i < n; i++) if (hz[i] > 5 && hz[i - 1] > 5) { float w = logf(hz[i - 1] / hz[i]) - mean, x = (mv[i] + mv[i - 1]) / 2; c += w * cosf(6.2831853f * x / s); d += w * sinf(6.2831853f * x / s); a += fabsf(w); }
        c = hypotf(c, d); if (a > 0 && c / a > best) best = c / a, bs = s;
    }
    return best > .35f ? bs : 0;
}
